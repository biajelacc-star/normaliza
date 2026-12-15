from conftest import findings


def test_reference_layout_flagged(problem):
    (f,) = findings(problem, "UFMG-REF-001")
    assert f["affected_count"] == 2
    assert "justificado" in f["detected_value"]
    assert all(p["excerpt"].startswith(("BARTHES", "SOUZA")) for p in f["location"]["paragraphs"])


def test_reference_layout_conform(conform):
    assert findings(conform, "UFMG-REF-001") == []


def test_references_out_of_alphabetical_order_are_flagged_as_recommendation():
    import io
    from docx import Document
    from conftest import analyze_simulated
    doc = Document()
    doc.add_heading("1 INTRODUÇÃO", 1)
    doc.add_paragraph("Texto.")
    doc.add_heading("REFERÊNCIAS", 1)
    for ref in ("SOUZA, Ana. Obra B. 2020.", "BARTHES, Roland. Obra A. 1970."):
        p = doc.add_paragraph(ref)
        p.paragraph_format.line_spacing = 1.0
    buf = io.BytesIO(); doc.save(buf)
    fs = findings(analyze_simulated("refs.docx", buf.getvalue()), "UFMG-REF-001")
    assert any("ordem alfabética" in f["detected_value"] for f in fs)
    assert all(f["severity"] == "attention" and f["automation"] != "safe" for f in fs)
