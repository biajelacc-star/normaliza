"""Correções amarelas de prontidão pública, 2026-12-15."""
import io
import zipfile

import pytest

from security.upload_validation import UploadRejected, validate_upload


def _zip(parts):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in parts.items():
            z.writestr(name, data)
    return buf.getvalue()


BASE = {"[Content_Types].xml": b"<Types/>", "word/document.xml": b"<x/>"}


def test_dtd_in_any_xml_part_rejected():
    data = _zip({**BASE, "word/styles.xml": b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY e "y">]><x/>'})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("t.docx", data)
    assert exc.value.code == "dtd"


def test_dtd_utf16_after_long_comment_rejected():
    xml = ("<!--" + "x" * 5000 + "--><!DOCTYPE x [<!ENTITY e 'y'>]><x/>").encode("utf-16")
    data = _zip({**BASE, "word/_rels/document.xml.rels": xml})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("t.docx", data)
    assert exc.value.code == "dtd"


def test_pdf_tool_timeout_is_inconclusive(monkeypatch):
    import subprocess
    from export_engine import render

    def boom(*a, **k):
        assert k.get("timeout")
        raise subprocess.TimeoutExpired(cmd="pdfinfo", timeout=k["timeout"])

    monkeypatch.setattr(render.subprocess, "run", boom)
    assert render._pdf_tool(["pdfinfo", "x.pdf"]) is None


def test_safe_download_name():
    import sys
    sys.path.insert(0, "backend")
    from api.main import _ascii_name

    assert _ascii_name('meu "tcc" ção') == "meu_tcc_cao"
    assert _ascii_name("///") == "documento"
