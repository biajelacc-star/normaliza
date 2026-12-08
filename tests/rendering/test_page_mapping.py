import pytest

from export_engine.render import libreoffice_available
from pipeline import analyze_bytes

pytestmark = pytest.mark.skipif(not libreoffice_available(), reason="LibreOffice ausente")


def test_every_paragraph_located_and_pages_monotonic(conform_bytes):
    res = analyze_bytes("c.docx", conform_bytes, locate_pages=True)
    pm = res["structure"]["page_mapping"]
    assert pm["located"] == pm["paragraphs_with_text"]
    pages = [h["page"] for h in res["structure"]["outline"]]
    assert pages == sorted(pages)
    by_text = {h["text"]: h["page"] for h in res["structure"]["outline"]}
    # títulos primários com "quebra de página antes": cada um numa página nova
    assert by_text["SUMÁRIO"] < by_text["1 INTRODUÇÃO"] < by_text["REFERÊNCIAS"]
    assert res["_original_pdf"][:4] == b"%PDF"


def test_finding_locations_carry_page(problem_bytes):
    res = analyze_bytes("p.docx", problem_bytes, locate_pages=True)
    locs = [p for f in res["diagnosis"]["findings"] for p in f["location"].get("paragraphs", [])]
    assert locs and all(isinstance(p["page"], int) and p["page"] >= 1 for p in locs)


def test_without_rendering_pages_are_absent(problem):
    assert problem["structure"]["pages"] is None
