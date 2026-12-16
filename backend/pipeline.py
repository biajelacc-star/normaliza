"""Fluxo vertical: validação -> leitura -> diagnóstico -> correção -> exportação.

Usado pela API e pela linha de comando (cli.py)."""
from __future__ import annotations

from correction_engine.apply import CorrectionRejected, apply_corrections, sha256
from document_analyzer.coverage import coverage_notes
from document_analyzer.structure import analyze, iter_body_paragraphs, paragraph_text
from document_processor.ooxml import DocxPackage, w
from export_engine.render import compare_renders, render_pdf
from rules_engine.engine import diagnose
from rules_engine.loader import load_profile
from security.limits import run_limited
from security.upload_validation import validate_upload


def analyze_bytes(
    filename: str,
    data: bytes,
    profile_id: str = "UFMG_TCC_GRADUACAO",
    content_type: str | None = None,
    profile: dict | None = None,
    sandbox: bool = False,
) -> dict:
    """Diagnostica o documento com o perfil indicado.

    `profile` permite passar um perfil já carregado (testes, extensões futuras).
    A trava de validação humana fica no motor (engine.diagnose) e vale para
    qualquer perfil, inclusive este. Com sandbox=True (API), a análise roda num
    processo com limites de tempo, CPU e memória (security/limits.py)."""
    profile = profile if profile is not None else load_profile(profile_id)
    if sandbox:
        return run_limited(_analyze_impl, filename, data, content_type, profile)
    return _analyze_impl(filename, data, content_type, profile)


def _analyze_impl(filename: str, data: bytes, content_type: str | None, profile: dict) -> dict:
    info = validate_upload(filename, data, content_type)
    pkg = DocxPackage.from_bytes(data)
    model = analyze(pkg)
    structure = model.to_dict()
    profile_id = profile["id"]
    diagnosis = diagnose(model, profile)
    digest = sha256(data)
    diagnosis["original_sha256"] = digest
    meta = {
        "filename": info.filename,
        "size_bytes": info.size_bytes,
        "sha256": digest,
        "warnings": info.warnings,
        "limitations": coverage_notes(pkg, structure),
        "profile_id": profile_id,
    }
    return {"meta": meta, "structure": structure, "diagnosis": diagnosis}


def correct_bytes(
    original: bytes,
    diagnosis: dict,
    finding_ids: list[str],
    render: bool = True,
    choices: dict[str, str] | None = None,
    sandbox: bool = False,
    pdf_degradation: bool = False,
) -> dict:
    """Aplica as correções autorizadas e confere o resultado.

    Com render=True (padrão, e sempre na API), o original e a cópia são
    renderizados em PDF e comparados; se a conferência falhar ou for
    inconclusiva, a cópia NÃO é entregue (CorrectionRejected). render=False
    existe só para a linha de comando (--sem-pdf) e marca a revisão como não
    conferida visualmente. Com sandbox=True (API), a aplicação das correções roda
    num processo limitado; a renderização tem limites próprios (render.py).

    pdf_degradation=True (só no deploy gratuito, por ambiente) entrega o DOCX
    corrigido e o relatório quando o PDF não coube no ambiente (tempo limite,
    memória, servidor ocupado, LibreOffice ausente), declarando que a
    conferência visual ficou pendente. Se os dois PDFs foram gerados e a
    comparação falhou (texto ou imagens), a cópia continua bloqueada: isso é
    sinal de integridade, não de recurso."""
    if sandbox:
        result = run_limited(apply_corrections, original, diagnosis, finding_ids, choices)
    else:
        result = apply_corrections(original, diagnosis, finding_ids, choices)
    if not render:
        result["render"] = {"ok": None, "checks": [], "note": "PDF não gerado nem conferido (opção explícita)."}
        return result
    pkg = DocxPackage.from_bytes(result["revised_bytes"])
    body = pkg.xml("word/document.xml").find(w("body"))
    texts = [paragraph_text(p) for p in iter_body_paragraphs(body)]
    ro, rr = render_pdf(original), render_pdf(result["revised_bytes"])
    cmp = compare_renders(ro, rr, texts)
    if not cmp["ok"] and pdf_degradation and not (ro.get("ok") and rr.get("ok")):
        # Falha de recurso na geração do PDF: degrada com honestidade.
        reasons = [r.get("error") for r in (ro, rr) if not r.get("ok") and r.get("error")]
        cmp = {
            **cmp,
            "ok": None,
            "degraded": True,
            "note": (
                "O PDF de conferência não foi gerado neste ambiente ("
                + "; ".join(dict.fromkeys(reasons))
                + "). O DOCX corrigido e o relatório foram entregues, mas a "
                "conferência visual continua pendente: abra o DOCX e confira "
                "páginas, quebras e imagens antes de entregar o trabalho."
            ),
        }
        result["render"] = cmp
        return result
    if not cmp["ok"]:
        raise CorrectionRejected(
            "A conferência do PDF da cópia falhou ou ficou inconclusiva; a cópia não foi entregue.",
            {"ok": False, "checks": result["integrity"]["checks"] + cmp["checks"]},
        )
    cmp["pdf_bytes"] = rr["pdf_bytes"]
    result["render"] = cmp
    return result
