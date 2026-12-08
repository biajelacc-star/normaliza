"""Privacidade em produção: retenção dos documentos, cabeçalhos e logs.

- Retenção: cada documento (original, revisões, PDFs, relatórios) é apagado
  por inteiro depois de NORMALIZA_RETENTION_HOURS (padrão 24 h). A limpeza
  roda ao iniciar a API, antes de cada envio e pelo script
  scripts/purge_storage.py (para agendar no servidor).
- Cabeçalhos: respostas da API não ficam em cache nem enviam Referer.
- Logs: o log de acesso do servidor troca o identificador do documento por
  "<id>"; o conteúdo dos trabalhos nunca é registrado.
"""
from __future__ import annotations

import logging
import os
import re
import shutil
import stat
import time
from pathlib import Path

UUID_RE = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
DEFAULT_RETENTION_HOURS = 24.0


def retention_hours() -> float:
    return float(os.environ.get("NORMALIZA_RETENTION_HOURS", DEFAULT_RETENTION_HOURS))


def remove_document_tree(path: Path) -> None:
    """Apaga a pasta do documento inteira, inclusive o original somente leitura."""
    for f in path.rglob("*"):
        if f.is_file():
            f.chmod(stat.S_IRUSR | stat.S_IWUSR)
    shutil.rmtree(path)


def purge_expired(storage: Path, hours: float | None = None, now: float | None = None) -> list[str]:
    """Apaga documentos mais antigos que o prazo. Devolve os IDs apagados.

    A idade vem da data de modificação da pasta do documento, que o envio cria;
    revisões novas não prolongam o prazo (a pasta raiz não muda)."""
    hours = retention_hours() if hours is None else hours
    if hours <= 0 or not storage.exists():
        return []
    limit = (now if now is not None else time.time()) - hours * 3600
    removed = []
    for d in storage.iterdir():
        if d.is_dir() and UUID_RE.fullmatch(d.name):
            meta = d / "meta.json"
            created = (meta if meta.exists() else d).stat().st_mtime
            if created < limit:
                remove_document_tree(d)
                removed.append(d.name)
    return removed


PRIVACY_HEADERS = {
    "Cache-Control": "no-store",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}


class RedactIdsFilter(logging.Filter):
    """Troca identificadores de documento por <id> nas linhas de log."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.args, tuple):
            record.args = tuple(UUID_RE.sub("<id>", a) if isinstance(a, str) else a for a in record.args)
        if isinstance(record.msg, str):
            record.msg = UUID_RE.sub("<id>", record.msg)
        return True


def install_log_redaction() -> None:
    for name in ("uvicorn.access", "uvicorn.error", "fastapi"):
        logger = logging.getLogger(name)
        if not any(isinstance(f, RedactIdsFilter) for f in logger.filters):
            logger.addFilter(RedactIdsFilter())
