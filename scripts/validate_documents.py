"""Bateria de validação com documentos DOCX (reais e anonimizados, ou sintéticos).

Uso:
    python3 scripts/validate_documents.py PASTA [--saida relatorio.md] [--json] [--sem-pdf]

Para cada .docx da pasta:
1. lê a estrutura e registra o que o analisador reconheceu, por categoria
   (títulos e níveis, sumário, paginação, tabelas, imagens, legendas, notas,
   cabeçalhos e rodapés, quebras, orientação, objetos não avaliados);
2. diagnostica com o perfil real (o que o usuário veria hoje);
3. com conferência SIMULADA, aplica todas as correções disponíveis (primeira
   opção quando há alternativas) e confere integridade e, salvo --sem-pdf, o PDF;
   o original nunca é alterado;
4. se existir NOME.esperado.json ao lado do arquivo (gabarito preenchido por
   pessoa), compara o reconhecido com o esperado.

Por privacidade, o relatório traz só contagens e o início do hash de cada
arquivo, nunca trechos do texto. Nada é enviado para fora da máquina.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "tests"), str(ROOT / "tests" / "fixtures")]

from pipeline import analyze_bytes, correct_bytes  # noqa: E402

# Categorias da bateria: chave do gabarito -> (rótulo, função sobre o resultado da análise)
CATEGORIES = {
    "titulos_por_nivel": ("Títulos por nível", lambda s, m: _levels(s)),
    "sumario_campo": ("Sumário por campo automático", lambda s, m: s["inventory"]["has_toc_field"]),
    "sumario_entradas": ("Entradas de sumário", lambda s, m: s["roles"].get("toc", 0)),
    "numero_pagina": ("Número de página (onde, tamanho, formato)", lambda s, m: _page_numbers(s)),
    "tabelas": ("Tabelas", lambda s, m: s["inventory"]["tables"]),
    "imagens": ("Imagens", lambda s, m: s["inventory"]["images"]),
    "legendas": ("Legendas", lambda s, m: s["roles"].get("caption", 0)),
    "fontes_ilustracoes": ("Indicações de fonte", lambda s, m: s["roles"].get("source_note", 0)),
    "notas_rodape": ("Notas de rodapé", lambda s, m: s["inventory"]["footnotes"]),
    "cabecalhos": ("Cabeçalhos", lambda s, m: s["inventory"]["headers"]),
    "rodapes": ("Rodapés", lambda s, m: s["inventory"]["footers"]),
    "quebras_pagina": ("Quebras de página", lambda s, m: s["inventory"]["page_breaks"]),
    "quebras_secao": ("Quebras de seção por tipo", lambda s, m: s["inventory"]["section_breaks"]),
    "secoes_paisagem": ("Seções em paisagem", lambda s, m: s["inventory"]["landscape_sections"]),
    "citacoes_longas": ("Citações longas reconhecidas", lambda s, m: s["roles"].get("long_quote", 0)),
    "nao_avaliados": ("Elementos não avaliados", lambda s, m: {x["kind"]: x["count"] for x in m.get("limitations", [])}),
}


def _levels(structure: dict) -> dict:
    out: dict[str, int] = {}
    for h in structure["outline"]:
        key = str(h["level"])
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items()))


def _page_numbers(structure: dict) -> list[dict]:
    return [
        {"onde": h["zone"], "tamanho": h["page_field_sizes"], "formato": h["page_field_format"] or "padrão",
         "alinhamento": h["page_field_alignment"]}
        for h in structure["headers"] + structure.get("footers", []) if h["has_page_field"]
    ]


def validate_file(path: Path, render: bool = True) -> dict:
    from conftest import simulated_verified_profile

    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    row: dict = {"arquivo": path.name, "sha256": digest[:12]}
    try:
        real = analyze_bytes(path.name, data)
    except Exception as exc:  # noqa: BLE001
        row["erro_leitura"] = f"{type(exc).__name__}: {getattr(exc, 'message', exc)}"
        return row
    s, meta = real["structure"], real["meta"]
    row["reconhecido"] = {k: fn(s, meta) for k, (_, fn) in CATEGORIES.items()}
    row["perfil_real"] = {
        "ocorrencias": len(real["diagnosis"]["findings"]),
        "regras_aplicadas": [r["rule_id"] for r in real["diagnosis"]["rule_results"] if r["status"] not in ("disabled", "not_implemented")],
    }
    sim = analyze_bytes(path.name, data, profile=simulated_verified_profile())
    findings = sim["diagnosis"]["findings"]
    row["simulado"] = {
        "ocorrencias_por_regra": _count(f["rule_id"] for f in findings),
        "corrigiveis": sum(1 for f in findings if f["fix"] or f["fix_options"]),
    }
    ids = [f["id"] for f in findings if f["fix"] or f["fix_options"]]
    choices = {f["id"]: f["fix_options"][0]["id"] for f in findings if f["fix_options"]}
    if ids:
        try:
            out = correct_bytes(data, sim["diagnosis"], ids, render=render, choices=choices)
            row["correcao"] = {
                "integridade": out["integrity"]["ok"],
                "pdf": (out.get("render") or {}).get("ok"),
                "aplicadas": sum(1 for c in out["changelog"] if c["status"] == "applied"),
                "parciais_ou_bloqueadas": sum(1 for c in out["changelog"] if c["status"] != "applied"),
            }
        except Exception as exc:  # noqa: BLE001
            row["correcao"] = {"recusada": getattr(exc, "message", str(exc))}
    else:
        row["correcao"] = {"aplicadas": 0}
    assert path.read_bytes() == data, "o original foi alterado"
    expected = path.with_name(path.stem + ".esperado.json")
    if expected.exists():
        exp = json.loads(expected.read_text(encoding="utf-8"))
        row["comparacao"] = {
            k: {"esperado": v, "reconhecido": row["reconhecido"].get(k), "ok": v == row["reconhecido"].get(k)}
            for k, v in exp.items() if k in CATEGORIES
        }
    return row


def _count(items) -> dict:
    out: dict = {}
    for i in items:
        out[i] = out.get(i, 0) + 1
    return dict(sorted(out.items()))


def version_info() -> dict:
    """Versão usada na rodada: perfil e commit do código (para comparar rodadas)."""
    import subprocess

    from rules_engine.loader import load_profile

    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                                timeout=10).stdout.strip() or "desconhecido"
        dirty = bool(subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True,
                                    timeout=10).stdout.strip())
    except (OSError, subprocess.SubprocessError):
        commit, dirty = "desconhecido", False
    return {"perfil": "UFMG_TCC_GRADUACAO", "versao_perfil": load_profile("UFMG_TCC_GRADUACAO")["version"],
            "commit": commit + (" (com alterações locais)" if dirty else "")}


def to_markdown(rows: list[dict], folder: str) -> str:
    v = version_info()
    L = [f"# Bateria de validação: `{folder}`", "",
         f"Versão: perfil {v['perfil']} {v['versao_perfil']}, código {v['commit']}.", "",
         f"{len(rows)} documento(s). Contagens apenas; o texto dos documentos não é reproduzido.", ""]
    for row in rows:
        L += [f"## {row['arquivo']} (sha256 {row['sha256']}…)", ""]
        if "erro_leitura" in row:
            L += [f"- **Leitura recusada:** {row['erro_leitura']}", ""]
            continue
        L += ["| Categoria | Reconhecido | Esperado (gabarito) | Confere |", "|---|---|---|---|"]
        comp = row.get("comparacao", {})
        for k, (label, _) in CATEGORIES.items():
            got = json.dumps(row["reconhecido"][k], ensure_ascii=False)
            if k in comp:
                L.append(f"| {label} | {got} | {json.dumps(comp[k]['esperado'], ensure_ascii=False)} | {'sim' if comp[k]['ok'] else '**não**'} |")
            else:
                L.append(f"| {label} | {got} | sem gabarito | — |")
        pr, sm, cr = row["perfil_real"], row["simulado"], row["correcao"]
        L += ["",
              f"- **Perfil real:** {pr['ocorrencias']} ocorrência(s); regras aplicadas: {', '.join(pr['regras_aplicadas']) or 'nenhuma'}.",
              f"- **Conferência simulada:** ocorrências por regra {json.dumps(sm['ocorrencias_por_regra'], ensure_ascii=False)}; "
              f"{sm['corrigiveis']} corrigível(is).",
              f"- **Correção de todas (simulada):** {json.dumps(cr, ensure_ascii=False)}",
              ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--saida")
    ap.add_argument("--sem-pdf", action="store_true")
    ap.add_argument("--json", action="store_true", help="também grava o resultado em JSON ao lado do relatório")
    args = ap.parse_args(argv)
    folder = Path(args.pasta)
    files = sorted(p for p in folder.glob("*.docx") if not p.name.startswith("~$"))
    rows = []
    for f in files:
        try:
            rows.append(validate_file(f, render=not args.sem_pdf))
        except Exception:  # noqa: BLE001
            rows.append({"arquivo": f.name, "sha256": "?", "erro_leitura": traceback.format_exc(limit=1)})
    md = to_markdown(rows, folder.name)
    if args.saida:
        Path(args.saida).write_text(md, encoding="utf-8")
        if args.json:
            Path(args.saida).with_suffix(".json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        print(md)
    failed = [r for r in rows if "erro_leitura" in r or r.get("correcao", {}).get("integridade") is False
              or any(not c["ok"] for c in r.get("comparacao", {}).values())]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
