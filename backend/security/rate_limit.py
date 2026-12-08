"""Limite de requisições por cliente (janela deslizante, em memória).

Configuração: NORMALIZA_RATE_LIMIT="20/600" (20 requisições a cada 600 s por
cliente, nos endpoints que processam documentos). "0" desliga.
O cliente é o IP da conexão; atrás de proxy reverso, defina
NORMALIZA_TRUST_PROXY=1 para usar o IP que o proxy reverso acrescentou a
X-Forwarded-For (o último da lista; os anteriores vêm do cliente e podem ser
forjados para fugir do limite).
Em mais de uma instância do servidor, trocar por um armazenamento
compartilhado (Redis, por exemplo).
"""
from __future__ import annotations

import math
import os
import threading
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, max_requests: int, window_s: float):
        self.max_requests = max_requests
        self.window_s = window_s
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    @classmethod
    def from_env(cls) -> "RateLimiter":
        spec = os.environ.get("NORMALIZA_RATE_LIMIT", "20/600")
        if spec.strip() == "0":
            return cls(0, 1)
        n, _, window = spec.partition("/")
        return cls(int(n), float(window or 60))

    @property
    def enabled(self) -> bool:
        return self.max_requests > 0

    def check(self, key: str, now: float | None = None) -> float:
        """Registra a requisição. Retorna 0 se permitida, ou os segundos de espera."""
        if not self.enabled:
            return 0.0
        now = time.monotonic() if now is None else now
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] >= self.window_s:
                hits.popleft()
            if len(hits) >= self.max_requests:
                return max(math.ceil(self.window_s - (now - hits[0])), 1)
            hits.append(now)
            if len(self._hits) > 10_000:  # evita crescer sem limite
                for k in [k for k, v in self._hits.items() if not v]:
                    del self._hits[k]
            return 0.0


def client_key(request) -> str:
    if os.environ.get("NORMALIZA_TRUST_PROXY") == "1":
        fwd = request.headers.get("x-forwarded-for", "")
        if fwd:
            return fwd.split(",")[-1].strip()
    return request.client.host if request.client else "desconhecido"
