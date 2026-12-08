"""Verificação de integridade entre o original e a cópia corrigida.

Qualquer falha bloqueia a exportação: a cópia não é entregue.
"""
from __future__ import annotations

import io
import zipfile
from collections import Counter

from document_analyzer.structure import paragraph_text
from document_processor.ooxml import NS, parse_xml, w

COUNTED_TAGS = [
    ("parágrafos", w("p")),
    ("tabelas", w("tbl")),
    ("linhas de tabela", w("tr")),
    ("desenhos/imagens", w("drawing")),
    ("objetos VML", w("pict")),
    ("hyperlinks", w("hyperlink")),
    ("quebras de seção", w("sectPr")),
    ("campos (início)", w("fldChar")),
    ("campos simples", w("fldSimple")),
    ("referências de nota de rodapé", w("footnoteReference")),
    ("referências de nota final", w("endnoteReference")),
    ("marcadores", w("bookmarkStart")),
    ("comentários (âncoras)", w("commentRangeStart")),
    ("inserções controladas", w("ins")),
    ("exclusões controladas", w("del")),
    ("quebras", w("br")),
    ("controles de conteúdo", w("sdt")),
]
REL_ATTRS = [f"{{{NS['r']}}}id", f"{{{NS['r']}}}embed", f"{{{NS['r']}}}link"]


def _check(name: str, ok: bool, detail: str = "") -> dict:
    return {"name": name, "ok": bool(ok), "detail": detail}


def verify(original: bytes, revised: bytes, modified_parts: set[str]) -> dict:
    checks = []
    try:
        zo = zipfile.ZipFile(io.BytesIO(original))
        zr = zipfile.ZipFile(io.BytesIO(revised))
    except zipfile.BadZipFile:
        return {"ok": False, "checks": [_check("Pacote ZIP abre", False, "A cópia não é um ZIP válido.")]}

    names_o = [i.filename for i in zo.infolist()]
    names_r = [i.filename for i in zr.infolist()]
    checks.append(_check("Mesmas partes do pacote, na mesma ordem", names_o == names_r,
                         "" if names_o == names_r else f"diferença: {sorted(set(names_o) ^ set(names_r))}"))

    changed_unexpected = [n for n in names_o if n in names_r and n not in modified_parts and zo.read(n) != zr.read(n)]
    checks.append(_check("Partes não editadas idênticas byte a byte (imagens, estilos, cabeçalhos…)",
                         not changed_unexpected, ", ".join(changed_unexpected)))

    try:
        do = parse_xml(zo.read("word/document.xml"))
        dr = parse_xml(zr.read("word/document.xml"))
        checks.append(_check("document.xml bem formado", True))
    except Exception as exc:  # noqa: BLE001
        checks.append(_check("document.xml bem formado", False, str(exc)))
        return {"ok": False, "checks": checks}

    po = [paragraph_text(p) for p in do.iter(w("p"))]
    pr = [paragraph_text(p) for p in dr.iter(w("p"))]
    diff = [i for i, (a, b) in enumerate(zip(po, pr)) if a != b]
    checks.append(_check("Texto idêntico em todos os parágrafos", po == pr and not diff,
                         f"parágrafos divergentes: {diff[:10]}" if diff or len(po) != len(pr) else f"{len(po)} parágrafos conferidos"))

    for label, tagname in (("Códigos de campo idênticos", w("instrText")), ("Texto excluído (controlado) idêntico", w("delText"))):
        a = [t.text for t in do.iter(tagname)]
        b = [t.text for t in dr.iter(tagname)]
        checks.append(_check(label, a == b))

    mismatches = []
    for label, tagname in COUNTED_TAGS:
        a = sum(1 for _ in do.iter(tagname))
        b = sum(1 for _ in dr.iter(tagname))
        if a != b:
            mismatches.append(f"{label}: {a} → {b}")
    checks.append(_check("Contagem de elementos estruturais preservada", not mismatches, "; ".join(mismatches)))

    def rel_refs(root):
        c = Counter()
        for el in root.iter():
            for attr in REL_ATTRS:
                v = el.get(attr)
                if v:
                    c[v] += 1
        return c

    checks.append(_check("Referências a relações (imagens, links, cabeçalhos) preservadas", rel_refs(do) == rel_refs(dr)))

    # Outras partes XML editadas (ex.: notas de rodapé): mesmas garantias.
    for part in sorted(modified_parts - {"word/document.xml"}):
        label = {"word/footnotes.xml": "notas de rodapé", "word/endnotes.xml": "notas finais"}.get(part, part)
        try:
            xo, xr = parse_xml(zo.read(part)), parse_xml(zr.read(part))
        except Exception as exc:  # noqa: BLE001
            checks.append(_check(f"{label}: XML bem formado", False, str(exc)))
            continue
        to = [paragraph_text(p) for p in xo.iter(w("p"))]
        tr = [paragraph_text(p) for p in xr.iter(w("p"))]
        checks.append(_check(f"{label}: texto idêntico", to == tr, f"{len(to)} parágrafos conferidos"))
        miss = [lbl for lbl, tag in COUNTED_TAGS if sum(1 for _ in xo.iter(tag)) != sum(1 for _ in xr.iter(tag))]
        miss += ["marcas de nota"] if sum(1 for _ in xo.iter(w("footnoteRef"))) != sum(1 for _ in xr.iter(w("footnoteRef"))) else []
        checks.append(_check(f"{label}: estrutura preservada", not miss and rel_refs(xo) == rel_refs(xr), "; ".join(miss)))

    try:
        import docx  # python-docx: abre como o Word abriria o pacote

        docx.Document(io.BytesIO(revised))
        checks.append(_check("Abre com python-docx", True))
    except Exception as exc:  # noqa: BLE001
        checks.append(_check("Abre com python-docx", False, str(exc)))

    return {"ok": all(c["ok"] for c in checks), "checks": checks}
