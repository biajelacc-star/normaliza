"""Fluxo vertical: validação -> leitura -> diagnóstico -> correção -> exportação.

Usado pela API e pela linha de comando (cli.py)."""
from __future__ import annotations

from correction_engine.apply import apply_corrections, sha256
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
    profile: dict | None = None,
) -> dict:
    """Diagnostica o documento com o perfil indicado.

    `profile` permite passar um perfil já carregado (testes, extensões futuras).
    A trava de validação humana fica no motor (engine.diagnose) e vale para
    qualquer perfil, inclusive este."""
    info = validate_upload(filename, data, content_type)
    pkg = DocxPackage.from_bytes(data)
    model = analyze(pkg)
    profile = profile if profile is not None else load_profile(profile_id)
    profile_id = profile["id"]
    diagnosis = diagnose(model, profile)
    digest = sha256(data)
    diagnosis["original_sha256"] = digest
    meta = {
        "filename": info.filename,
        "size_bytes": info.size_bytes,
        "sha256": digest,
        "warnings": info.warnings,
        "profile_id": profile_id,
    }
    return {"meta": meta, "structure": model.to_dict(), "diagnosis": diagnosis}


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
        result["render"] = rd
    return result
