"""Documento sintético difícil e arquivo grande (noite de 15 para 16/12/2026).

Regressões que este documento expôs e que foram corrigidas na classificação
(document_analyzer/structure.py):
- citação longa com recuo errado de 2 cm caía como corpo de texto e a regra
  de citação nunca a via;
- título sem estilo formatado na mão recebia ocorrência de parágrafo comum,
  com correção que destruiria o título;
- legenda livre sem "Figura N", já correta em fonte 10, virava ocorrência
  de corpo de texto.
"""
import time

from conftest import analyze_simulated, findings
from difficult_builder import build_difficult_tcc, build_large_tcc
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from pipeline import analyze_bytes, correct_bytes


def _role(data: bytes, startswith: str) -> str:
    model = analyze(DocxPackage.from_bytes(data))
    return next(p.role for p in model.paragraphs if p.text.startswith(startswith))


def test_difficult_document_classification():
    data = build_difficult_tcc()
    model0 = analyze(DocxPackage.from_bytes(data))
    assert next(p.role for p in model0.paragraphs if p.text.strip() == "2 METODOLOGIA") == "heading_like"
    assert _role(data, "Amostra do tecido") == "caption"
    model = analyze(DocxPackage.from_bytes(data))
    quote = next(p for p in model.paragraphs if p.text.endswith("(BARTHES, 2009, p. 42)."))
    assert quote.role == "long_quote"
    assert model.inventory["tables"] == 1 and model.inventory["images"] == 1
    assert model.inventory["footnotes"] == 1


def test_difficult_document_findings_are_honest():
    result = analyze_simulated("dificil.docx", build_difficult_tcc())
    # Citação com recuo de 2 cm: a regra de citação aponta o recuo.
    cit = findings(result, "UFMG-CIT-002")
    assert cit and "2 cm" in cit[0]["detected_value"]
    # Título sem estilo e legenda livre não recebem ocorrência de corpo.
    body_rules = ("UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004", "UFMG-TIP-005")
    flagged = {
        p["index"]
        for rule in body_rules
        for f in findings(result, rule)
        for p in f["location"].get("paragraphs", [])
    }
    model = analyze(DocxPackage.from_bytes(build_difficult_tcc()))
    title_idx = next(p.index for p in model.paragraphs if p.text.strip() == "2 METODOLOGIA")
    caption_idx = next(p.index for p in model.paragraphs if p.text.startswith("Amostra do tecido"))
    assert title_idx not in flagged and caption_idx not in flagged
    # A limitação do título sem estilo é declarada, não silenciosa.
    assert any(l["kind"] == "heading_like" for l in result["meta"]["limitations"])
    # Sumário divergente: entrada órfã, título sem entrada e entrada sem folha.
    toc = [f["detected_value"] for f in findings(result, "UFMG-SUM-001")]
    assert any("sem título igual" in t for t in toc)
    assert any("sem entrada no sumário" in t for t in toc)
    assert any("sem número de folha" in t for t in toc)
    # Referências fora de ordem, com acento tratado (ÁVILA).
    ref = findings(result, "UFMG-REF-001")
    assert ref and "fora de ordem" in ref[0]["detected_value"]
    # Legenda numerada e fonte erradas continuam apontadas.
    small = [f["detected_value"] for f in findings(result, "UFMG-TIP-007")]
    assert any(t.startswith("legenda") for t in small)
    assert any(t.startswith("indicação de fonte") for t in small)


def test_difficult_document_correction_preserves_title_and_caption():
    data = build_difficult_tcc()
    result = analyze_simulated("dificil.docx", data)
    safe = [f["id"] for f in result["diagnosis"]["findings"] if f["fix"]]
    assert safe
    revised = correct_bytes(data, result["diagnosis"], safe, render=False)
    assert revised["integrity"]["ok"]
    model = analyze(DocxPackage.from_bytes(revised["revised_bytes"]))
    title = next(p for p in model.paragraphs if p.text.strip() == "2 METODOLOGIA")
    assert title.role == "heading_like"
    assert max(r.size_pt for r in title.runs) == 14  # correção de corpo não achatou o título
    caption = next(p for p in model.paragraphs if p.text.startswith("Amostra do tecido"))
    assert caption.role == "caption"


def test_large_document_diagnosis_is_fast_and_complete():
    data = build_large_tcc()
    start = time.perf_counter()
    result = analyze_bytes("grande.docx", data)
    elapsed = time.perf_counter() - start
    assert elapsed < 10, f"diagnóstico do documento grande levou {elapsed:.2f} s"
    inv = result["structure"]["inventory"]
    assert inv["tables"] == 10 and inv["images"] == 10
    assert len(result["structure"]["outline"]) >= 120
    # Perfil real: EST-002 e TIT-004 seguem desligadas, sem ocorrência delas.
    disabled = {r["rule_id"] for r in result["diagnosis"]["rule_results"] if r["status"] in ("disabled", "not_implemented")}
    assert {"UFMG-EST-002", "UFMG-TIT-004"} <= disabled
    assert not findings(result, "UFMG-EST-002") and not findings(result, "UFMG-TIT-004")
