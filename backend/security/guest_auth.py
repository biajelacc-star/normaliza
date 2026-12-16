"""Acesso controlado de convidados por senha única (deploy gratuito).

Modo convidado é opt-in por ambiente e nunca abre sem senha:

- NORMALIZA_GUEST_MODE=1 liga a proteção da API;
- NORMALIZA_GUEST_PASSWORD guarda a senha (só no ambiente do servidor,
  nunca no código nem no repositório). Sem ela, ou curta demais, a API
  recusa subir em modo convidado;
- a sessão é um cookie assinado com HMAC derivado da senha, validade curta
  (NORMALIZA_SESSION_HOURS, padrão 2 h). Trocar a senha invalida sessões;
- a comparação da senha usa hmac.compare_digest sobre os hashes, para não
  vazar o tamanho nem o prefixo por tempo de resposta.

Isto é acesso de convidados, não login por pessoa: quem tem a senha entra.
Para público aberto continua faltando login e chave por documento
(documentation/PUBLICACAO.md).
"""
from __future__ import annotations

import hashlib
import hmac
import os
import time
from dataclasses import dataclass

COOKIE_NAME = "normaliza_sessao"
MIN_PASSWORD_LEN = 8
DEFAULT_SESSION_HOURS = 2.0


class GuestConfigError(RuntimeError):
    """Configuração de convidados inválida: o serviço não deve subir."""


@dataclass(frozen=True)
class GuestConfig:
    enabled: bool
    password: str = ""
    session_hours: float = DEFAULT_SESSION_HOURS
    cookie_secure: bool = True
    ephemeral_storage: bool = False

    @classmethod
    def from_env(cls, env: dict | None = None) -> "GuestConfig":
        env = os.environ if env is None else env
        enabled = env.get("NORMALIZA_GUEST_MODE", "0") == "1"
        if not enabled:
            return cls(enabled=False)
        password = env.get("NORMALIZA_GUEST_PASSWORD", "")
        if len(password) < MIN_PASSWORD_LEN:
            raise GuestConfigError(
                "NORMALIZA_GUEST_MODE=1 exige NORMALIZA_GUEST_PASSWORD com pelo menos "
                f"{MIN_PASSWORD_LEN} caracteres, definida só no ambiente do servidor. "
                "Sem senha, o modo convidado não sobe."
            )
        try:
            hours = float(env.get("NORMALIZA_SESSION_HOURS", DEFAULT_SESSION_HOURS))
        except ValueError:
            raise GuestConfigError("NORMALIZA_SESSION_HOURS precisa ser um número de horas.") from None
        if not 0 < hours <= 12:
            raise GuestConfigError("NORMALIZA_SESSION_HOURS precisa ficar entre 0 e 12 horas (sessão curta).")
        return cls(
            enabled=True,
            password=password,
            session_hours=hours,
            cookie_secure=env.get("NORMALIZA_COOKIE_SECURE", "1") != "0",
            ephemeral_storage=env.get("NORMALIZA_EPHEMERAL_STORAGE", "0") == "1",
        )

    def check_password(self, candidate: str) -> bool:
        if not self.enabled or not candidate.strip():  # espaço colado ao copiar a senha não reprova
            return False
        return hmac.compare_digest(
            hashlib.sha256(candidate.strip().encode("utf-8")).digest(),
            hashlib.sha256(self.password.encode("utf-8")).digest(),
        )

    def _signing_key(self) -> bytes:
        return hashlib.sha256(b"normaliza-sessao\0" + self.password.encode("utf-8")).digest()

    def issue_token(self, now: float | None = None) -> str:
        expires = int((time.time() if now is None else now) + self.session_hours * 3600)
        payload = str(expires)
        sig = hmac.new(self._signing_key(), payload.encode("ascii"), hashlib.sha256).hexdigest()
        return f"{payload}.{sig}"

    def valid_token(self, token: str | None, now: float | None = None) -> bool:
        if not self.enabled or not token or "." not in token:
            return False
        payload, _, sig = token.partition(".")
        expected = hmac.new(self._signing_key(), payload.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return False
        try:
            expires = int(payload)
        except ValueError:
            return False
        return expires > (time.time() if now is None else now)
