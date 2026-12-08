"""Limites de tempo, CPU e memória para processar documentos (produção).

`run_limited` executa uma função num processo filho (método spawn, sem herdar
threads do servidor). No filho são aplicados limites do sistema operacional
(RLIMIT_AS para memória, RLIMIT_CPU para CPU); no pai, um tempo limite de
relógio. Estourou qualquer limite: o filho é encerrado e o chamador recebe
ProcessingLimitExceeded com uma mensagem clara. Exceções normais do
processamento (arquivo recusado, correção recusada) atravessam intactas.

Configuração por variáveis de ambiente:
  NORMALIZA_PROCESS_TIMEOUT_S  (padrão 120)
  NORMALIZA_PROCESS_MEMORY_MB  (padrão 2048, espaço de endereçamento do filho)
  NORMALIZA_PROCESS_CPU_S      (padrão 90)
"""
from __future__ import annotations

import multiprocessing
import os
import resource
from dataclasses import dataclass


@dataclass(frozen=True)
class Limits:
    timeout_s: float = 120.0
    memory_mb: int = 2048
    cpu_s: int = 90

    @classmethod
    def from_env(cls) -> "Limits":
        return cls(
            timeout_s=float(os.environ.get("NORMALIZA_PROCESS_TIMEOUT_S", cls.timeout_s)),
            memory_mb=int(os.environ.get("NORMALIZA_PROCESS_MEMORY_MB", cls.memory_mb)),
            cpu_s=int(os.environ.get("NORMALIZA_PROCESS_CPU_S", cls.cpu_s)),
        )


MESSAGES = {
    "timeout": "O processamento ultrapassou o tempo limite e foi interrompido. O documento pode ser grande ou complexo demais para esta versão.",
    "memory": "O processamento ultrapassou o limite de memória e foi interrompido. O documento pode ser grande ou complexo demais para esta versão.",
    "cpu": "O processamento ultrapassou o limite de uso de CPU e foi interrompido.",
    "crashed": "O processamento foi interrompido de forma inesperada. Nenhuma cópia foi gerada.",
}


class ProcessingLimitExceeded(Exception):
    def __init__(self, code: str, message: str | None = None):
        self.code = code
        self.message = message or MESSAGES.get(code, MESSAGES["crashed"])
        super().__init__(self.message)

    def __reduce__(self):
        return (type(self), (self.code, self.message))


def _apply_rlimits(limits: Limits) -> None:
    mem = limits.memory_mb * 1024 * 1024
    for res, value in ((resource.RLIMIT_AS, mem), (resource.RLIMIT_CPU, limits.cpu_s)):
        soft, hard = resource.getrlimit(res)
        if hard != resource.RLIM_INFINITY:
            value = min(value, hard)
        resource.setrlimit(res, (value, hard))


def _child(conn, limits: Limits, fn, args, kwargs) -> None:
    try:
        _apply_rlimits(limits)
        try:
            payload = ("ok", fn(*args, **kwargs))
        except MemoryError:
            payload = ("limit", "memory")
        except BaseException as exc:  # noqa: BLE001 - devolvida ao pai
            payload = ("error", exc)
        try:
            conn.send(payload)
        except MemoryError:
            conn.send(("limit", "memory"))
        except Exception as exc:  # exceção ou resultado não serializável
            conn.send(("error", RuntimeError(f"Falha ao devolver o resultado: {type(exc).__name__}")))
    finally:
        conn.close()


def run_limited(fn, *args, limits: Limits | None = None, **kwargs):
    limits = limits or Limits.from_env()
    ctx = multiprocessing.get_context("spawn")
    recv_end, send_end = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_child, args=(send_end, limits, fn, args, kwargs), daemon=True)
    proc.start()
    send_end.close()
    try:
        if not recv_end.poll(limits.timeout_s):
            proc.kill()
            raise ProcessingLimitExceeded("timeout")
        try:
            status, payload = recv_end.recv()
        except EOFError:
            # o filho morreu sem responder: SIGXCPU/SIGKILL por limite, ou falha nativa
            proc.join(5)
            code = "cpu" if proc.exitcode in (-24, -9) else "crashed"  # 24 = SIGXCPU
            raise ProcessingLimitExceeded(code) from None
    finally:
        recv_end.close()
        proc.join(5)
        if proc.is_alive():
            proc.kill()
            proc.join(5)
    if status == "ok":
        return payload
    if status == "limit":
        raise ProcessingLimitExceeded(payload)
    raise payload
