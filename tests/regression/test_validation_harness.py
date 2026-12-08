"""A bateria de validação (scripts/validate_documents.py) roda o fluxo completo,
compara com o gabarito humano e não expõe texto dos documentos."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _harness():
    spec = importlib.util.spec_from_file_location("validate_documents", ROOT / "scripts" / "validate_documents.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_harness_reports_categories_corrections_and_gabarito(tmp_path, problem_bytes):
    from layout_builder import build_layout_doc

    (tmp_path / "a.docx").write_bytes(problem_bytes)
    (tmp_path / "b.docx").write_bytes(build_layout_doc())
    (tmp_path / "b.esperado.json").write_text(json.dumps({
        "sumario_campo": True, "secoes_paisagem": 1, "quebras_secao": {"continuous": 1, "nextPage": 1},
        "tabelas": 0}), encoding="utf-8")
    h = _harness()
    out = tmp_path / "rel.md"
    assert h.main([str(tmp_path), "--saida", str(out), "--sem-pdf", "--json"]) == 0
    rows = {r["arquivo"]: r for r in json.loads(out.with_suffix(".json").read_text(encoding="utf-8"))}
    assert set(rows["a.docx"]["reconhecido"]) == set(h.CATEGORIES)
    assert rows["a.docx"]["correcao"]["integridade"] is True
    assert all(c["ok"] for c in rows["b.docx"]["comparacao"].values())
    assert (tmp_path / "a.docx").read_bytes() == problem_bytes
    md = out.read_text(encoding="utf-8")
    assert "INTRODUÇÃO" not in md and "moda" not in md.lower()  # nada do texto do documento


def test_harness_fails_when_gabarito_disagrees(tmp_path):
    from layout_builder import build_layout_doc

    (tmp_path / "b.docx").write_bytes(build_layout_doc())
    (tmp_path / "b.esperado.json").write_text(json.dumps({"secoes_paisagem": 2}), encoding="utf-8")
    assert _harness().main([str(tmp_path), "--saida", str(tmp_path / "r.md"), "--sem-pdf"]) == 1
    assert "| Seções em paisagem | 1 | 2 | **não** |" in (tmp_path / "r.md").read_text(encoding="utf-8")


def test_unreadable_file_is_reported_not_skipped(tmp_path):
    (tmp_path / "quebrado.docx").write_bytes(b"isto nao e um docx")
    assert _harness().main([str(tmp_path), "--saida", str(tmp_path / "r.md"), "--sem-pdf"]) == 1
    assert "Leitura recusada" in (tmp_path / "r.md").read_text(encoding="utf-8")
