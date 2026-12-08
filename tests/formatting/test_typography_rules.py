from conftest import findings, para_indexes


def _body_texts(result, f):
    return [p["excerpt"] for p in f["location"]["paragraphs"]]


def test_font_family_is_attention_because_rule_is_suggestion(problem):
    (f,) = findings(problem, "UFMG-TIP-001")
    assert f["severity"] == "attention"
    assert f["detected_value"] == "Calibri"
    # Sugestão com alternativas: nenhuma fonte é imposta, as duas são opções.
    assert f["fix"] is None
    assert [o["fix"]["params"]["font"] for o in f["fix_options"]] == ["Times New Roman", "Arial"]
    assert "já usada" in f["fix_options"][0]["label"]  # só informa qual já predomina


def test_font_size_ignores_captions_tables_and_pretextual(problem):
    fs = findings(problem, "UFMG-TIP-002")
    texts = [t for f in fs for t in _body_texts(problem, f)]
    assert not any(t.startswith(("Tabela 1", "Figura 1", "Fonte:", "UNIVERSIDADE", "Grupo")) for t in texts)


def test_line_spacing_groups_by_detected_value(problem):
    values = sorted(f["detected_value"] for f in findings(problem, "UFMG-TIP-003"))
    assert values == ["1", "1,15"]


def test_conforming_paragraph_is_not_flagged(problem, problem_bytes):
    from conftest import para_by_text

    # o parágrafo justificado, 1,5, recuo 1,25, Times 12 não pode aparecer
    candidates = [p for p in problem["structure"]["outline"]]
    assert candidates  # sanidade
    flagged = {i for rid in ("UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004", "UFMG-TIP-005") for f in findings(problem, rid) for i in para_indexes(f)}
    from document_analyzer.structure import analyze
    from document_processor.ooxml import DocxPackage

    model = analyze(DocxPackage.from_bytes(problem_bytes))
    good = [p.index for p in model.paragraphs if p.role == "body" and p.props["first_line_twips"] == 709]
    assert good and not (set(good) & flagged)


def test_footnote_size_detected_without_automatic_fix(problem):
    (f,) = findings(problem, "UFMG-TIP-006")
    assert f["fix"] is None and f["severity"] == "error"


def test_conforming_document_has_no_typography_findings(conform):
    for rid in ("UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004", "UFMG-TIP-005", "UFMG-TIP-006"):
        assert findings(conform, rid) == []
