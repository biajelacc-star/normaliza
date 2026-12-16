"""Confere a configuração de produção ANTES de abrir o acesso.

    python3 scripts/check_production.py            # usa as variáveis de ambiente atuais

Sai com código 1 se algum item bloqueante falhar. Não lê nem imprime
documentos; não imprime valores de segredos.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def checks(env: dict) -> list[tuple[str, bool, str]]:
    out = []
    storage = Path(env.get("NORMALIZA_STORAGE", ROOT / "storage" / "documents")).resolve()
    out.append(("Armazenamento fora do repositório", ROOT not in storage.parents and storage != ROOT,
                f"NORMALIZA_STORAGE = {storage}"))
    out.append(("Armazenamento fora da pasta pública do frontend", "public" not in storage.parts, ""))
    ret = env.get("NORMALIZA_RETENTION_HOURS", "24")
    try:
        ok = 0 < float(ret) <= 72
    except ValueError:
        ok = False
    out.append(("Retenção automática ativa (até 72 h)", ok, f"NORMALIZA_RETENTION_HOURS = {ret}"))
    cors = [o.strip() for o in env.get("NORMALIZA_CORS", "http://localhost:3000").split(",")]
    cors_ok = all(o.startswith("https://") and "localhost" not in o and o != "*" for o in cors)
    out.append(("CORS só para a origem real, em https", cors_ok, ", ".join(cors)))
    out.append(("Leitura isolada (sandbox) ligada", env.get("NORMALIZA_SANDBOX", "1") != "0", ""))
    rate = env.get("NORMALIZA_RATE_LIMIT", "20/600")
    out.append(("Limite de requisições ligado", rate not in ("0", "", "off"), rate))
    api = env.get("NEXT_PUBLIC_API_URL", "")
    out.append(("Frontend aponta para a API em https", urlparse(api).scheme == "https", api or "não definida"))
    guest = env.get("NORMALIZA_GUEST_MODE", "0") == "1"
    if guest:
        pw = env.get("NORMALIZA_GUEST_PASSWORD", "")
        out.append(("Modo convidado com senha no ambiente (nunca no código)", len(pw) >= 8,
                    "senha definida" if len(pw) >= 8 else "NORMALIZA_GUEST_PASSWORD ausente ou curta"))
        try:
            session_ok = 0 < float(env.get("NORMALIZA_SESSION_HOURS", "2")) <= 12
        except ValueError:
            session_ok = False
        out.append(("Sessão de convidados curta (até 12 h)", session_ok,
                    f"NORMALIZA_SESSION_HOURS = {env.get('NORMALIZA_SESSION_HOURS', '2')}"))
        out.append(("Cookie de sessão só em https", env.get("NORMALIZA_COOKIE_SECURE", "1") != "0", ""))
    out.append(("LibreOffice instalado (PDF de conferência)", bool(shutil.which("soffice")), ""))
    out.append(("pdftotext e pdfimages instalados", bool(shutil.which("pdftotext") and shutil.which("pdfimages")), ""))
    return out


def main() -> int:
    results = checks(dict(os.environ))
    for name, ok, detail in results:
        print(f"[{'ok' if ok else 'FALHA'}] {name}" + (f" — {detail}" if detail else ""))
    failed = [r for r in results if not r[1]]
    print("\nConfiguração pronta." if not failed else f"\n{len(failed)} item(ns) bloqueante(s).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
