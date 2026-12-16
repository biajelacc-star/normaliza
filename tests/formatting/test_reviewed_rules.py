"""Regras conferidas nas Diretrizes UFMG, seção 2.2: conteúdo conferido por
Bianca em 08/12/2026 e evidência literal registrada em 15/12/2026 para 16 regras."""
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
# Evidência literal da seção 2.2 registrada em 15/12/2026 (página impressa 8,
# página do PDF 9). TIT-001 e TIT-002 ativadas em 2026-12-15, leitura combinada.
WITH_EVIDENCE = {
    "UFMG-PAG-001", "UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005", "UFMG-PAG-006",
    "UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004", "UFMG-TIP-005",
    "UFMG-TIP-006", "UFMG-TIP-007", "UFMG-TIT-001", "UFMG-TIT-002", "UFMG-TIT-003",
    "UFMG-CIT-001", "UFMG-CIT-002", "UFMG-CIT-003", "UFMG-NUM-001", "UFMG-NUM-002",
    "UFMG-EST-001", "UFMG-EST-002", "UFMG-SUM-001", "UFMG-RES-001", "UFMG-REF-001",
}
# seção, página impressa e página do PDF conferidas em 2026-12-15
PAGES = {rid: ("2.2", 8, 9) for rid in WITH_EVIDENCE}
PAGES.update({"UFMG-EST-001": ("3", 10, 11), "UFMG-EST-002": ("3", 10, 11),
              "UFMG-SUM-001": ("3.2.10", 26, 27), "UFMG-REF-001": ("3.4.1", 29, 30),
              "UFMG-CIT-003": ("2", 7, 8), "UFMG-RES-001": ("3.2.8", 22, 23)})
DISABLED = {"UFMG-EST-002"}


def test_reviewed_rules_record_who_where_and_behavior():
    rules = _rules()
    reviewed = [r for r in rules.values() if r["validation"]["status"] == "human_verified"]
    assert {r["id"] for r in reviewed} == WITH_EVIDENCE
    for r in reviewed:
        section, printed, pdf = PAGES[r["id"]]
        assert r["source"]["section"] == section
        assert r["engine_behavior"]
        assert r["source"]["page_printed"]["status"] == "recorded" and r["source"]["page_printed"]["value"] == printed
        assert r["source"]["page_pdf"]["status"] == "recorded" and r["source"]["page_pdf"]["value"] == pdf
        assert r["source"]["excerpt"] and r["source"]["excerpt_verified"] is True
        assert r["normative_force_confirmed"] is True
        # EST-002 porque
        # aviso condicional ao curso não vira ocorrência permanente
        assert r["enabled"] is (r["id"] not in DISABLED)


def test_pagination_display_was_conferred_in_the_remaining_rules():
    r = _rules()["UFMG-NUM-001"]
    assert r["validation"]["status"] == "human_verified" and r["enabled"] is True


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


def test_pagination_size_implemented_and_active():
    r = _rules()["UFMG-NUM-002"]
    assert r["enabled"] is True and r["source"]["excerpt"]
    assert "cabeçalhos e rodapés" in r["engine_behavior"]


def test_findings_expose_behavior_and_paraphrase_without_literal_excerpt(problem):
    f = findings(problem, "UFMG-PAG-002")[0]
    assert f["engine_behavior"] and f["rule_description"]
    # licença: trecho literal fica na evidência interna, não vai ao usuário
    assert "source_excerpt" not in f and "excerpt" not in f["source"]
