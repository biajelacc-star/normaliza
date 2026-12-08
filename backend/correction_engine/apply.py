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


class CorrectionRejected(Exception):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply_corrections(original: bytes, diagnosis: dict, finding_ids: list[str]) -> dict:
    if diagnosis.get("original_sha256") and diagnosis["original_sha256"] != sha256(original):
        raise CorrectionRejected("O diagnóstico não corresponde a este arquivo original.")

    by_id = {f["id"]: f for f in diagnosis["findings"]}
    unknown = [i for i in finding_ids if i not in by_id]
    if unknown:
        raise CorrectionRejected(f"Ocorrências inexistentes: {unknown}")
    not_fixable = [i for i in finding_ids if not by_id[i].get("fix")]
    if not_fixable:
        raise CorrectionRejected(f"Ocorrências sem correção automática (exigem ação manual): {not_fixable}")
    if not finding_ids:
        raise CorrectionRejected("Nenhuma correção foi autorizada.")

    pkg = DocxPackage.from_bytes(original)
    doc = pkg.xml("word/document.xml")
    body = doc.find(w("body"))
    sect_prs = [p.find(f"{w('pPr')}/{w('sectPr')}") for p in body.iter(w("p")) if p.find(f"{w('pPr')}/{w('sectPr')}") is not None]
    if body.find(w("sectPr")) is not None:
        sect_prs.append(body.find(w("sectPr")))
    ctx = FixContext(
        paragraphs=iter_body_paragraphs(body),
        sect_prs=sect_prs,
        resolver=StyleResolver(DocxPackage.from_bytes(original)),
        pkg=pkg,
    )

    changelog = []
    for fid in sorted(finding_ids):
        f = by_id[fid]
        fixer = FIXERS.get(f["fix"]["action"])
        if fixer is None:
            raise CorrectionRejected(f"Ação desconhecida: {f['fix']['action']}")
        try:
            touched = fixer(ctx, f["fix"]["params"])
        except FixError as exc:
            raise CorrectionRejected(f"Correção {fid} interrompida: {exc}") from exc
        changelog.append({
            "finding_id": fid,
            "rule_id": f["rule_id"],
            "rule_title": f["rule_title"],
            "action": f["fix"]["action"],
            "before": f["detected_value"],
            "after": f["expected_value"],
            "targets": touched,
            "source": f["source_label"],
            "applied_at": datetime.now(timezone.utc).isoformat(),
        })

    modified = {"word/document.xml"} | ctx.modified_parts
    replacements = {name: serialize_xml(pkg.xml(name)) for name in modified}
    revised = pkg.to_bytes(replacements)
    integrity = verify(original, revised, modified)
    if not integrity["ok"]:
        raise CorrectionRejected("A verificação de integridade falhou; a cópia corrigida não foi gerada.", integrity)
    return {
        "revised_bytes": revised,
        "revised_sha256": sha256(revised),
        "changelog": changelog,
        "integrity": integrity,
        "modified_parts": sorted(modified),
    }
