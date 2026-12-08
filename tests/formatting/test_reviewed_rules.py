"""Regras ajustadas pela conferência de Bianca (Diretrizes UFMG, seção 2.2, p. 8, 08/12/2026)."""
import io

from docx import Document
from docx.shared import Cm, Pt

from conftest import analyze_simulated, findings
from correction_engine.apply import apply_corrections
from rules_engine.loader import load_profile

SUGGESTIONS = ("UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004")


def _rules():
    return {r["id"]: r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"]}


# ---------------------------------------------------- registro da conferência
def test_reviewed_rules_record_who_where_and_behavior():
    rules = _rules()
    reviewed = [r for r in rules.values() if r["validation"]["status"] == "human_verified"]
    assert {r["id"] for r in reviewed} >= {"UFMG-PAG-001", "UFMG-TIP-005", "UFMG-TIT-001", "UFMG-CIT-002"}
    for r in reviewed:
        assert r["validation"]["verified_by"] == "Bianca"
        assert r["source"]["section"] == "2.2"
        # "página 8" da conferência não diz se é impressa ou do PDF: nenhum dos dois é preenchido
        for key in ("page_printed", "page_pdf"):
            assert r["source"][key]["status"] == "pending" and r["source"][key]["value"] is None
            assert "página 8" in r["source"][key]["note"]
        assert r["engine_behavior"]
        # trecho literal ainda não registrado: nada pode estar ligado
        assert r["source"]["excerpt"] is None and r["source"]["excerpt_verified"] is False
        assert r["enabled"] is False


def test_item_not_mentioned_in_review_stays_unverified():
    assert _rules()["UFMG-NUM-001"]["validation"]["status"] == "source_located"


# ------------------------------------------------------------------ sugestões
def test_suggestions_are_recommendations_never_errors():
    rules = _rules()
    for rid in SUGGESTIONS:
        r = rules[rid]
        assert r["normative_force"] == "recommended" and r["normative_force_confirmed"] is True
        assert r["severity"] == "attention" and r["automation"] != "safe"


def test_suggestion_findings_are_attention_and_not_in_safe_batch(problem):
    fs = [f for rid in SUGGESTIONS for f in findings(problem, rid)]
    assert fs and all(f["severity"] == "attention" and f["automation"] == "assisted" for f in fs)


def test_cli_safe_batch_excludes_suggestions(problem):
    safe = {f["rule_id"] for f in problem["diagnosis"]["findings"] if f["fix"] and f["automation"] == "safe"}
    assert not safe & set(SUGGESTIONS)


# ------------------------------------------------------------------ orientação
def test_landscape_allowed_for_any_information_not_only_figures():
    r = _rules()["UFMG-PAG-006"]
    assert "qualquer informação impossível de representar em retrato" in r["description"]
    assert r["normative_force"] == "conditional" and r["automation"] == "none"


# -------------------------------------------------------- separação de parágrafos
def _doc(paragraph_setup) -> bytes:
    doc = Document()
    doc.add_heading("1 INTRODUÇÃO", 1)
    p = doc.add_paragraph("Texto do parágrafo de teste. " * 8)
    paragraph_setup(p.paragraph_format)
    doc.add_heading("REFERÊNCIAS", 1)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _set(**kw):
    def setup(pf):
        for k, v in kw.items():
            setattr(pf, k, v)
    return setup


def test_whole_paragraph_left_indent_is_accepted():
    assert findings(analyze_simulated("a.docx", _doc(_set(left_indent=Cm(1.25)))), "UFMG-TIP-005") == []


def test_first_line_indent_is_accepted():
    assert findings(analyze_simulated("b.docx", _doc(_set(first_line_indent=Cm(1.25)))), "UFMG-TIP-005") == []


def test_space_between_paragraphs_is_accepted():
    assert findings(analyze_simulated("c.docx", _doc(_set(space_after=Cm(1.5)))), "UFMG-TIP-005") == []


def test_no_separation_offers_three_forms_without_imposing_first_line():
    (f,) = findings(analyze_simulated("d.docx", _doc(_set())), "UFMG-TIP-005")
    labels = [o["label"] for o in f["fix_options"]]
    assert any("só na primeira linha" in x for x in labels) and any("todo o parágrafo" in x for x in labels)
    assert "primeira linha" not in f["expected_value"]


# ------------------------------------------------------- elementos de fonte menor
def test_captions_and_sources_rule(problem, problem_bytes):
    fs = findings(problem, "UFMG-TIP-007")
    assert {f["detected_value"].split(":")[0] for f in fs} == {"legenda", "indicação de fonte"}
    excerpts = [p["excerpt"] for f in fs for p in f["location"]["paragraphs"]]
    assert any(e.startswith("Tabela 1") for e in excerpts) and any(e.startswith("Fonte:") for e in excerpts)
    out = apply_corrections(problem_bytes, problem["diagnosis"], [f["id"] for f in fs],
                            choices={f["id"]: "tamanho_10" for f in fs})
    assert out["integrity"]["ok"]
    assert findings(analyze_simulated("r.docx", out["revised_bytes"]), "UFMG-TIP-007") == []


def test_small_text_keeps_size_already_within_10_or_11(problem, problem_bytes):
    from document_analyzer.structure import analyze
    from document_processor.ooxml import DocxPackage

    fs = findings(problem, "UFMG-TIP-007")
    out = apply_corrections(problem_bytes, problem["diagnosis"], [f["id"] for f in fs],
                            choices={f["id"]: "tamanho_10" for f in fs})
    m = analyze(DocxPackage.from_bytes(out["revised_bytes"]))
    caption = next(p for p in m.paragraphs if p.text.startswith("Tabela 1"))
    assert {r.size_pt for r in caption.runs} == {11.0}  # já estava em 11: mantido
    assert caption.props["line_multiple"] == 1.0


def test_pagination_size_implemented_but_still_disabled():
    r = _rules()["UFMG-NUM-002"]
    assert r["enabled"] is False and r["source"]["excerpt"] is None
    assert "cabeçalhos e rodapés" in r["engine_behavior"]


def test_findings_expose_behavior_and_excerpt_field(problem):
    f = findings(problem, "UFMG-PAG-002")[0]
    assert f["engine_behavior"] and "source_excerpt" in f
