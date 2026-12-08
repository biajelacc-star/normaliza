"""O mesmo trabalho salvo por outro editor (LibreOffice) gera XML diferente.
O diagnóstico deve ser equivalente e a correção deve manter a integridade."""
import subprocess
from pathlib import Path

import pytest

from export_engine.render import libreoffice_available
from conftest import analyze_simulated
from pipeline import correct_bytes

pytestmark = pytest.mark.skipif(not libreoffice_available(), reason="LibreOffice ausente")


def _lo_resave(data: bytes, tmp: Path) -> bytes:
    src = tmp / "a.docx"
    src.write_bytes(data)
    prof = f"-env:UserInstallation=file://{tmp / 'prof'}"
    subprocess.run(["soffice", prof, "--headless", "--convert-to", "odt", "--outdir", str(tmp / "odt"), str(src)], capture_output=True, timeout=180)
    subprocess.run(["soffice", prof, "--headless", "--convert-to", "docx:MS Word 2007 XML", "--outdir", str(tmp / "out"), str(tmp / "odt" / "a.odt")], capture_output=True, timeout=180)
    return (tmp / "out" / "a.docx").read_bytes()


def test_equivalent_diagnosis_and_safe_correction(problem, problem_bytes, tmp_path):
    resaved = _lo_resave(problem_bytes, tmp_path)
    res = analyze_simulated("lo.docx", resaved)
    rules = lambda r: sorted((f["rule_id"], f["detected_value"]) for f in r["diagnosis"]["findings"] if f["fix"])  # noqa: E731
    assert rules(res) == rules(problem)
    ids = [f["id"] for f in res["diagnosis"]["findings"] if f["fix"]]
    out = correct_bytes(resaved, res["diagnosis"], ids, render=False)
    assert out["integrity"]["ok"]
