"""DOCX-002: comparação estrutural estrita entre original e cópia corrigida.

Ideia: as correções só podem mexer num conjunto fechado de propriedades de
formatação. Removendo essas propriedades das duas árvores, o XML canônico
(C14N) do original e o da cópia precisam ser idênticos. Isso cobre, sem
precisar enumerar, namespaces, markup alternativo (mc:AlternateContent),
caixas de texto, equações, campos, comentários, marcadores, objetos,
células mescladas, propriedades de seção, revisões controladas etc.

Além disso, toda diferença restante (nas propriedades permitidas) precisa
cair num parágrafo ou numa seção que o usuário autorizou.
"""
from __future__ import annotations

from copy import deepcopy

from lxml import etree

from document_processor.ooxml import w

# Propriedades que algum fixer pode alterar. Qualquer outra mudança bloqueia.
ALLOWED_CHILDREN = {
    w("pPr"): {w("spacing"), w("ind"), w("jc"), w("pageBreakBefore")},
    w("rPr"): {w("sz"), w("szCs"), w("rFonts"), w("b"), w("bCs"), w("caps")},
    w("sectPr"): {w("pgSz"), w("pgMar")},
}


def _strip_allowed(root: etree._Element) -> etree._Element:
    tree = deepcopy(root)
    for parent_tag, allowed in ALLOWED_CHILDREN.items():
        for parent in list(tree.iter(parent_tag)):
            for child in list(parent):
                if child.tag in allowed:
                    parent.remove(child)
    # pPr/rPr vazios podem ter sido criados pela correção: neutralizar nos dois lados
    for tag in (w("pPr"), w("rPr")):
        for el in list(tree.iter(tag)):
            if len(el) == 0 and not el.attrib:
                el.getparent().remove(el)
    return tree


def _c14n(el: etree._Element) -> bytes:
    return etree.tostring(el, method="c14n")


def _first_difference(a: etree._Element, b: etree._Element, path: str = "") -> str:
    here = f"{path}/{etree.QName(a).localname if isinstance(a.tag, str) else a.tag}"
    if a.tag != b.tag:
        return f"{here}: elemento {a.tag} virou {b.tag}"
    if dict(a.attrib) != dict(b.attrib):
        return f"{here}: atributos diferentes"
    if (a.text or "") != (b.text or ""):
        return f"{here}: texto diferente"
    ca, cb = list(a), list(b)
    if len(ca) != len(cb):
        return f"{here}: {len(ca)} filhos → {len(cb)}"
    for x, y in zip(ca, cb):
        if _c14n(x) != _c14n(y):
            return _first_difference(x, y, here)
    if (a.tail or "") != (b.tail or ""):
        return f"{here}: texto após o elemento diferente"
    return f"{here}: diferença de namespace ou serialização"


def only_allowed_properties_changed(orig_root: etree._Element, rev_root: etree._Element) -> tuple[bool, str]:
    so, sr = _strip_allowed(orig_root), _strip_allowed(rev_root)
    if _c14n(so) == _c14n(sr):
        return True, ""
    return False, _first_difference(so, sr)


def _para_signature(p: etree._Element) -> bytes:
    q = deepcopy(p)
    ppr = q.find(w("pPr"))
    if ppr is not None:
        sp = ppr.find(w("sectPr"))
        if sp is not None:
            ppr.remove(sp)  # mudança de seção é contada à parte
    return _c14n(q)


def _sect_prs(body: etree._Element) -> list[etree._Element]:
    out = [p.find(f"{w('pPr')}/{w('sectPr')}") for p in body.iter(w("p")) if p.find(f"{w('pPr')}/{w('sectPr')}") is not None]
    if body.find(w("sectPr")) is not None:
        out.append(body.find(w("sectPr")))
    return out


def changed_targets(orig_root: etree._Element, rev_root: etree._Element) -> dict:
    """Índices (na ordem de w:p do corpo) e seções (1 = primeira) que mudaram."""
    bo, br = orig_root.find(w("body")), rev_root.find(w("body"))
    po, pr = list(bo.iter(w("p"))), list(br.iter(w("p")))
    paragraphs = {i for i, (a, b) in enumerate(zip(po, pr)) if _para_signature(a) != _para_signature(b)}
    so, sr = _sect_prs(bo), _sect_prs(br)
    sections = {i + 1 for i, (a, b) in enumerate(zip(so, sr)) if _c14n(a) != _c14n(b)}
    return {"paragraphs": paragraphs, "sections": sections}


def _nested_paragraph_parents(root: etree._Element) -> dict[int, set[int]]:
    """Para cada parágrafo, os índices dos parágrafos que o contêm (caixas de texto)."""
    body = root.find(w("body"))
    paras = list(body.iter(w("p")))
    index = {id(p): i for i, p in enumerate(paras)}
    out: dict[int, set[int]] = {}
    for i, p in enumerate(paras):
        anc, cur = set(), p.getparent()
        while cur is not None:
            if cur.tag == w("p") and id(cur) in index:
                anc.add(index[id(cur)])
            cur = cur.getparent()
        out[i] = anc
    return out


def unauthorized_changes(orig_root, rev_root, authorized: dict) -> dict:
    ch = changed_targets(orig_root, rev_root)
    ok_paras = set(authorized.get("paragraphs", set()))
    # Um parágrafo que contém um parágrafo autorizado (caixa de texto) muda junto.
    parents = _nested_paragraph_parents(orig_root)
    for i in list(ok_paras):
        ok_paras |= parents.get(i, set())
    return {
        "paragraphs": sorted(ch["paragraphs"] - ok_paras),
        "sections": sorted(ch["sections"] - set(authorized.get("sections", set()))),
    }
