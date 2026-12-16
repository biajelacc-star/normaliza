"""Aplicação de correções autorizadas.

Toda revisão parte do original intacto e aplica apenas os IDs autorizados.
Isso torna cada revisão reprodutível e reversível: desfazer é gerar outra
revisão sem aquele ID.
"""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from document_analyzer.structure import iter_body_paragraphs
from document_processor.ooxml import DocxPackage, serialize_xml, w
from document_processor.styles import StyleResolver

from .fixes import FIXERS, FixContext, FixError
from .integrity import verify


def unsafe_reason(p) -> str | None:
    """DOCX-001: parágrafos em que uma correção de formatação não é segura.

    Alteração de formatação controlada pendente (pPrChange/rPrChange): mexer
    nas propriedades misturaria a correção com a revisão de outra pessoa."""
    if any(True for _ in p.iter(w("pPrChange"))) or any(True for _ in p.iter(w("rPrChange"))):
        return "Parágrafo com alteração de formatação controlada pendente; aceite ou rejeite a revisão no Word e analise de novo."
    return None


class CorrectionRejected(Exception):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __reduce__(self):  # atravessa o processo isolado (security/limits.py)
        return (type(self), (self.message, self.details))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply_corrections(original: bytes, diagnosis: dict, finding_ids: list[str], choices: dict[str, str] | None = None) -> dict:
    """`choices`: para ocorrências com mais de um modo válido (fix_options),
    o ID da opção escolhida pelo usuário. Sem escolha, a correção é recusada."""
    choices = choices or {}
    if diagnosis.get("original_sha256") and diagnosis["original_sha256"] != sha256(original):
        raise CorrectionRejected("O diagnóstico não corresponde a este arquivo original.")

    by_id = {f["id"]: f for f in diagnosis["findings"]}
    unknown = [i for i in finding_ids if i not in by_id]
    if unknown:
        raise CorrectionRejected("Alguma ocorrência selecionada não existe mais neste diagnóstico. Analise o arquivo de novo e selecione outra vez.")
    not_fixable = [i for i in finding_ids if not by_id[i].get("fix") and not by_id[i].get("fix_options")]
    if not_fixable:
        raise CorrectionRejected(f"{len(not_fixable)} ocorrência(s) selecionada(s) não têm correção automática e exigem ação manual. Desmarque essas e gere a cópia só com as corrigíveis.")
    resolved: dict[str, tuple[dict, str | None, str | None]] = {}
    for fid in finding_ids:
        f = by_id[fid]
        if f.get("fix_options"):
            options = {o["id"]: o for o in f["fix_options"]}
            choice = choices.get(fid)
            if choice not in options:
                raise CorrectionRejected(
                    f"A ocorrência {fid} admite mais de uma forma correta; escolha uma: {sorted(options)}."
                )
            resolved[fid] = (options[choice]["fix"], choice, options[choice]["label"])
        elif fid in finding_ids:
            resolved[fid] = (f["fix"], None, None)
    if not finding_ids:
        raise CorrectionRejected("Nenhuma correção foi autorizada. Marque pelo menos uma ocorrência corrigível ou baixe o relatório do diagnóstico.")

    pkg = DocxPackage.from_bytes(original)
    doc = pkg.xml("word/document.xml")
    body = doc.find(w("body"))
    sect_prs = [p.find(f"{w('pPr')}/{w('sectPr')}") for p in body.iter(w("p")) if p.find(f"{w('pPr')}/{w('sectPr')}") is not None]
    if body.find(w("sectPr")) is not None:
        sect_prs.append(body.find(w("sectPr")))
    ctx = FixContext(paragraphs=iter_body_paragraphs(body), sect_prs=sect_prs, resolver=StyleResolver(DocxPackage.from_bytes(original)))

    changelog = []
    for fid in sorted(finding_ids):
        f = by_id[fid]
        fix, choice, choice_label = resolved[fid]
        fixer = FIXERS.get(fix["action"])
        if fixer is None:
            raise CorrectionRejected(f"Ação desconhecida: {fix['action']}")
        params = dict(fix["params"])
        skipped = []
        if "paragraphs" in params:
            safe = []
            for idx in params["paragraphs"]:
                reason = unsafe_reason(ctx.paragraph(idx))
                if reason:
                    skipped.append({"paragraph": idx, "reason": reason})
                else:
                    safe.append(idx)
            params["paragraphs"] = safe
        try:
            touched = fixer(ctx, params) if params.get("paragraphs", True) else []
        except FixError as exc:
            raise CorrectionRejected(f"Correção {fid} interrompida: {exc}") from exc
        changelog.append({
            "status": "applied" if not skipped else ("blocked" if not touched else "partial"),
            "skipped": skipped,
            "finding_id": fid,
            "rule_id": f["rule_id"],
            "rule_title": f["rule_title"],
            "action": fix["action"],
            "choice": choice,
            "before": f["detected_value"],
            "after": choice_label or f["expected_value"],
            "targets": touched,
            "source": f["source_label"],
            "applied_at": datetime.now(timezone.utc).isoformat(),
        })

    modified = {"word/document.xml"}
    revised = pkg.to_bytes({"word/document.xml": serialize_xml(doc)})
    authorized = {
        "paragraphs": {t["paragraph"] for c in changelog for t in c["targets"] if "paragraph" in t},
        "sections": {t["section"] for c in changelog for t in c["targets"] if "section" in t},
    }
    integrity = verify(original, revised, modified, authorized)
    if not integrity["ok"]:
        raise CorrectionRejected("A verificação de integridade falhou; a cópia corrigida não foi gerada.", integrity)
    return {
        "revised_bytes": revised,
        "revised_sha256": sha256(revised),
        "changelog": changelog,
        "integrity": integrity,
        "modified_parts": sorted(modified),
    }
