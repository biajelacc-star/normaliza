import pytest

from export_engine.render import libreoffice_available
from pipeline import correct_bytes

pytestmark = pytest.mark.skipif(not libreoffice_available(), reason="LibreOffice ausente")


def test_revised_pdf_renders_and_matches_text(problem, problem_bytes):
    ids = [f["id"] for f in problem["diagnosis"]["findings"] if f["fix"]]
    out = correct_bytes(problem_bytes, problem["diagnosis"], ids, render=True)
    rd = out["render"]
    assert rd["ok"], rd
    assert rd["pdf_bytes"][:4] == b"%PDF"
    assert rd["pages"] >= 3  # inclui a seção em paisagem
    assert rd["text_coverage_ok"], rd["text_coverage"]
