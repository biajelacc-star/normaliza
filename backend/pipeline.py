"""Fluxo vertical: validação -> leitura -> diagnóstico -> correção -> exportação.

Usado pela API e pela linha de comando (cli.py)."""
from __future__ import annotations

from correction_engine.apply import apply_corrections, sha256
from document_analyzer.pages import assign_pages
from document_analyzer.structure import analyze, iter_body_paragraphs, paragraph_text
from document_processor.ooxml import DocxPackage, w
from export_engine.render import render_pdf, text_coverage
from rules_engine.engine import diagnose
from rules_engine.loader import load_profile
from security.upload_validation import validate_upload


def analyze_bytes(
    filename: str,
    data: bytes,
    profile_id: str = "UFMG_TCC_GRADUACAO",
    content_type: str | None = None,
    locate_pages: bool = False,
) -> dict:
    """Diagnostica o documento. Com locate_pages=True, renderiza o original em PDF
    (LibreOffice) para informar a página de cada ocorrência; o PDF volta em
    result["_original_pdf"] (bytes, fora do JSON)."""
    info = validate_upload(filename, data, content_type)
    pkg = DocxPackage.from_bytes(data)
    model = analyze(pkg)
    original_pdf = None
    page_note = None
    if locate_pages:
        rd = render_pdf(data)
        if rd.get("ok") and rd.get("page_texts"):
            assign_pages(model, rd["page_texts"])
            original_pdf = rd["pdf_bytes"]
        else:
            page_note = "Páginas não localizadas: " + (rd.get("error") or "texto do PDF indisponível") + "."
    profile = load_profile(profile_id)
    diagnosis = diagnose(model, profile)
    digest = sha256(data)
    diagnosis["original_sha256"] = digest
    meta = {
        "filename": info.filename,
        "size_bytes": info.size_bytes,
        "sha256": digest,
        "warnings": info.warnings + ([page_note] if page_note else []),
        "profile_id": profile_id,
    }
    result = {"meta": meta, "structure": model.to_dict(), "diagnosis": diagnosis}
    if original_pdf:
        result["_original_pdf"] = original_pdf
    return result


def correct_bytes(original: bytes, diagnosis: dict, finding_ids: list[str], render: bool = True) -> dict:
    result = apply_corrections(original, diagnosis, finding_ids)
    if render:
        rd = render_pdf(result["revised_bytes"])
        if rd.get("ok"):
            pkg = DocxPackage.from_bytes(result["revised_bytes"])
            body = pkg.xml("word/document.xml").find(w("body"))
            texts = [paragraph_text(p) for p in iter_body_paragraphs(body)]
            rd["text_coverage"] = text_coverage(texts, rd.pop("text", ""))
            rd["text_coverage_ok"] = rd["text_coverage"] >= 0.95
            rd.pop("page_texts", None)
        result["render"] = rd
    return result
