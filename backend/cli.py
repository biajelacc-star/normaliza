"""Uso pela linha de comando, sem servidor.

  python cli.py diagnosticar trabalho.docx
  python cli.py corrigir trabalho.docx --todas-seguras --saida trabalho_revisado.docx
  python cli.py corrigir trabalho.docx --ids finding_0001 finding_0003
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from correction_engine.apply import CorrectionRejected
from export_engine.report import build_markdown
from pipeline import analyze_bytes, correct_bytes
from security.upload_validation import UploadRejected


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="normaliza")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("diagnosticar")
    d.add_argument("arquivo")
    d.add_argument("--json", action="store_true")
    d.add_argument("--sem-paginas", action="store_true", help="não renderizar o original para localizar páginas")
    c = sub.add_parser("corrigir")
    c.add_argument("arquivo")
    c.add_argument("--ids", nargs="*", default=[])
    c.add_argument("--todas-seguras", action="store_true", help="autoriza todas as ocorrências com automação 'safe'")
    c.add_argument("--saida")
    c.add_argument("--sem-pdf", action="store_true")
    args = ap.parse_args(argv)

    path = Path(args.arquivo)
    data = path.read_bytes()
    try:
        res = analyze_bytes(path.name, data, locate_pages=args.cmd == "diagnosticar" and not getattr(args, 'sem_paginas', False))
        res.pop("_original_pdf", None)
    except UploadRejected as exc:
        print(f"Arquivo recusado: {exc.message}", file=sys.stderr)
        return 2

    if args.cmd == "diagnosticar":
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(build_markdown(res["meta"], res["structure"], res["diagnosis"]))
        return 0

    ids = list(args.ids)
    if args.todas_seguras:
        ids += [f["id"] for f in res["diagnosis"]["findings"] if f["fix"] and f["automation"] == "safe"]
    try:
        out = correct_bytes(data, res["diagnosis"], sorted(set(ids)), render=not args.sem_pdf)
    except CorrectionRejected as exc:
        print(f"Correção interrompida: {exc.message}", file=sys.stderr)
        if exc.details:
            print(json.dumps(exc.details, ensure_ascii=False, indent=2), file=sys.stderr)
        return 3
    target = Path(args.saida or path.with_name(path.stem + "_NORMALIZA.docx"))
    if target.resolve() == path.resolve():
        print("A saída não pode sobrescrever o original.", file=sys.stderr)
        return 4
    target.write_bytes(out["revised_bytes"])
    render = out.get("render") or {}
    if render.get("ok"):
        target.with_suffix(".pdf").write_bytes(render.pop("pdf_bytes"))
    revision = {"changelog": out["changelog"], "integrity": out["integrity"], "render": render}
    target.with_name(target.stem + "_relatorio.md").write_text(
        build_markdown(res["meta"], res["structure"], res["diagnosis"], revision), encoding="utf-8"
    )
    print(f"Cópia revisada: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
