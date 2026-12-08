"""Apaga documentos vencidos (retenção). Para agendar no servidor, por exemplo a cada hora:

    NORMALIZA_STORAGE=/var/lib/normaliza/documents python3 scripts/purge_storage.py
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from security.privacy import purge_expired, retention_hours  # noqa: E402

storage = Path(os.environ.get("NORMALIZA_STORAGE", ROOT / "storage" / "documents"))
removed = purge_expired(storage)
print(f"{len(removed)} documento(s) apagado(s); retenção de {retention_hours():g} h.")
