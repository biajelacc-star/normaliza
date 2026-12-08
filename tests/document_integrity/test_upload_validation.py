import io
import zipfile

import pytest

from security.upload_validation import UploadRejected, validate_upload


def _zip(entries: dict[str, bytes], compression=zipfile.ZIP_DEFLATED) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression) as z:
        for k, v in entries.items():
            z.writestr(k, v)
    return buf.getvalue()


@pytest.mark.parametrize("name,data,code", [
    ("trabalho.doc", b"x", "unsupported_format"),
    ("trabalho.pdf", b"%PDF", "unsupported_format"),
    ("trabalho.txt", b"x", "bad_extension"),
    ("trabalho.docx", b"", "empty"),
    ("trabalho.docx", bytes.fromhex("D0CF11E0A1B11AE1") + b"\0" * 100, "protected_or_legacy"),
    ("trabalho.docx", b"isto nao e zip", "not_zip"),
    ("trabalho.docx", b"PK\x03\x04quebrado", "corrupted"),
])
def test_rejections(name, data, code):
    with pytest.raises(UploadRejected) as exc:
        validate_upload(name, data)
    assert exc.value.code == code


def test_zip_without_word_parts_rejected():
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", _zip({"a.txt": b"oi"}))
    assert exc.value.code == "not_docx"


def test_macro_enabled_rejected():
    data = _zip({"[Content_Types].xml": b'<Types><Override ContentType="application/vnd.ms-word.document.macroEnabled.main+xml"/></Types>', "word/document.xml": b"<x/>"})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", data)
    assert exc.value.code == "macro_enabled"


def test_zip_bomb_rejected():
    data = _zip({"[Content_Types].xml": b"<Types/>", "word/document.xml": b"<x/>", "word/huge.xml": b"0" * (320 * 1024 * 1024)})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", data)
    # recusado pelo limite por entrada (mais cedo) ou pelo total/taxa
    assert exc.value.code in {"zip_bomb", "entry_too_large", "xml_too_large"}


def test_path_traversal_rejected():
    data = _zip({"[Content_Types].xml": b"<Types/>", "word/document.xml": b"<x/>", "../evil.xml": b"x"})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", data)
    assert exc.value.code == "unsafe_path"


def test_doctype_in_parts_is_refused_by_parser():
    from document_processor.ooxml import OOXMLError, parse_xml

    with pytest.raises(OOXMLError):
        parse_xml(b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY e SYSTEM "file:///etc/passwd">]><x>&e;</x>')


def test_valid_document_accepted(problem_bytes):
    info = validate_upload("tcc.docx", problem_bytes)
    assert info.entries > 5 and not info.has_macros


# ------------------------------------------------------------ SECURITY-001
def _zip_dup() -> bytes:
    import warnings

    buf = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("[Content_Types].xml", b"<Types/>")
            z.writestr("word/document.xml", b"<x/>")
            z.writestr("word/document.xml", b"<y/>")
    return buf.getvalue()


def test_duplicate_part_names_rejected():
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", _zip_dup())
    assert exc.value.code == "duplicate_part"


def test_case_insensitive_duplicates_rejected():
    data = _zip({"[Content_Types].xml": b"<Types/>", "word/document.xml": b"<x/>", "WORD/Document.xml": b"<y/>"})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", data)
    assert exc.value.code == "duplicate_part"


def test_single_huge_entry_rejected():
    data = _zip({"[Content_Types].xml": b"<Types/>", "word/document.xml": b"<x/>", "word/media/big.bin": b"0" * (101 * 1024 * 1024)})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", data)
    assert exc.value.code in {"entry_too_large", "zip_bomb"}


def test_high_ratio_medium_entry_rejected():
    data = _zip({"[Content_Types].xml": b"<Types/>", "word/document.xml": b"<x/>", "word/bomb.xml": b"0" * (5 * 1024 * 1024)})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", data)
    assert exc.value.code == "zip_bomb"


def test_backslash_paths_rejected():
    data = _zip({"[Content_Types].xml": b"<Types/>", "word/document.xml": b"<x/>", "word\\..\\evil.xml": b"x"})
    with pytest.raises(UploadRejected) as exc:
        validate_upload("x.docx", data)
    assert exc.value.code == "unsafe_path"


def test_real_documents_still_accepted(problem_bytes, conform_bytes):
    from complex_builder import build_complex_tcc

    for data in (problem_bytes, conform_bytes, build_complex_tcc()):
        validate_upload("ok.docx", data)
