"""Operações de correção. Cada uma altera apenas propriedades de formatação no
OOXML (pPr, rPr, sectPr) e nunca texto, relações, imagens ou campos."""
from __future__ import annotations

from dataclasses import dataclass

from lxml import etree

from document_analyzer.structure import own_runs, run_text
from document_processor.ooxml import (
    PPR_ORDER, RPR_ORDER, SECTPR_ORDER, cm_to_twips, ensure_ppr, ensure_rpr, get_or_create, w,
)
from document_processor.styles import StyleResolver


class FixError(Exception):
    pass


@dataclass
class FixContext:
    paragraphs: list[etree._Element]
    sect_prs: list[etree._Element]
    resolver: StyleResolver

    def paragraph(self, idx: int) -> etree._Element:
        if idx < 0 or idx >= len(self.paragraphs):
            raise FixError(f"Parágrafo {idx} inexistente no original.")
        return self.paragraphs[idx]

    def section(self, idx: int) -> etree._Element:
        if idx < 0 or idx >= len(self.sect_prs):
            raise FixError(f"Seção {idx + 1} inexistente no original.")
        return self.sect_prs[idx]


def _text_runs(p):
    return [r for r in own_runs(p) if run_text(r).strip()]


def _set_size(r, size_pt: float):
    rpr = ensure_rpr(r)
    val = str(int(round(size_pt * 2)))
    get_or_create(rpr, "sz", RPR_ORDER).set(w("val"), val)
    get_or_create(rpr, "szCs", RPR_ORDER).set(w("val"), val)


def _set_toggle(r, name: str, value: bool):
    rpr = ensure_rpr(r)
    el = get_or_create(rpr, name, RPR_ORDER)
    if value:
        el.attrib.pop(w("val"), None)
    else:
        el.set(w("val"), "0")


def _set_spacing_line(p, multiple: float):
    sp = get_or_create(ensure_ppr(p), "spacing", PPR_ORDER)
    sp.set(w("line"), str(int(round(multiple * 240))))
    sp.set(w("lineRule"), "auto")


def _set_indent(p, left_cm: float | None = None, first_line_cm: float | None = None):
    ind = get_or_create(ensure_ppr(p), "ind", PPR_ORDER)
    if left_cm is not None:
        ind.attrib.pop(w("start"), None)
        ind.set(w("left"), str(cm_to_twips(left_cm)))
    if first_line_cm is not None:
        ind.attrib.pop(w("hanging"), None)
        ind.attrib.pop(w("hangingChars"), None)
        ind.attrib.pop(w("firstLineChars"), None)
        ind.set(w("firstLine"), str(cm_to_twips(first_line_cm)))


def _set_jc(p, value: str):
    get_or_create(ensure_ppr(p), "jc", PPR_ORDER).set(w("val"), value)


# --------------------------------------------------------------- fixers
def set_page_size(ctx, params):
    changed = []
    for i in params["sections"]:
        sp = ctx.section(i)
        pgsz = get_or_create(sp, "pgSz", SECTPR_ORDER)
        if pgsz.get(w("orient")) == "landscape":
            continue  # nunca alterar seções em paisagem
        pgsz.set(w("w"), str(cm_to_twips(params["width_cm"])))
        pgsz.set(w("h"), str(cm_to_twips(params["height_cm"])))
        changed.append({"section": i + 1})
    return changed


def set_margin(ctx, params):
    changed = []
    side = params["side"]
    for i in params["sections"]:
        sp = ctx.section(i)
        pgsz = sp.find(w("pgSz"))
        if pgsz is not None and pgsz.get(w("orient")) == "landscape":
            continue
        pgmar = get_or_create(sp, "pgMar", SECTPR_ORDER)
        pgmar.set(w(side), str(cm_to_twips(params["value_cm"])))
        for req in ("top", "right", "bottom", "left", "header", "footer", "gutter"):
            if pgmar.get(w(req)) is None:  # atributos obrigatórios no schema
                pgmar.set(w(req), {"header": "708", "footer": "708", "gutter": "0"}.get(req, "1134"))
        changed.append({"section": i + 1})
    return changed


def set_run_font(ctx, params):
    font = params["font"]
    out = []
    for idx in params["paragraphs"]:
        p = ctx.paragraph(idx)
        for r in _text_runs(p):
            rf = get_or_create(ensure_rpr(r), "rFonts", RPR_ORDER)
            for attr in ("asciiTheme", "hAnsiTheme"):
                rf.attrib.pop(w(attr), None)
            rf.set(w("ascii"), font)
            rf.set(w("hAnsi"), font)
        out.append({"paragraph": idx})
    return out


def set_run_size(ctx, params):
    out = []
    for idx in params["paragraphs"]:
        p = ctx.paragraph(idx)
        for r in _text_runs(p):
            rpr = r.find(w("rPr"))
            va = rpr.find(w("vertAlign")) if rpr is not None else None
            if va is not None and va.get(w("val")) in ("superscript", "subscript"):
                continue
            _set_size(r, params["size_pt"])
        out.append({"paragraph": idx})
    return out


def set_line_spacing(ctx, params):
    for idx in params["paragraphs"]:
        _set_spacing_line(ctx.paragraph(idx), params["multiple"])
    return [{"paragraph": i} for i in params["paragraphs"]]


def set_alignment(ctx, params):
    for idx in params["paragraphs"]:
        _set_jc(ctx.paragraph(idx), params["value"])
    return [{"paragraph": i} for i in params["paragraphs"]]


def set_first_line_indent(ctx, params):
    for idx in params["paragraphs"]:
        _set_indent(ctx.paragraph(idx), first_line_cm=params["value_cm"])
    return [{"paragraph": i} for i in params["paragraphs"]]


def set_paragraph_gap(ctx, params):
    """Separação por espaço entre parágrafos: espaço depois, sem recuo de primeira linha."""
    gap = str(cm_to_twips(params["gap_cm"]))
    for idx in params["paragraphs"]:
        p = ctx.paragraph(idx)
        sp = get_or_create(ensure_ppr(p), "spacing", PPR_ORDER)
        sp.set(w("before"), "0")
        sp.set(w("after"), gap)
        for attr in ("beforeAutospacing", "afterAutospacing", "beforeLines", "afterLines"):
            sp.attrib.pop(w(attr), None)
        _set_indent(p, first_line_cm=0)
    return [{"paragraph": i} for i in params["paragraphs"]]


def set_left_indent(ctx, params):
    """Recuo esquerdo do parágrafo inteiro (sem recuo especial de primeira linha)."""
    for idx in params["paragraphs"]:
        _set_indent(ctx.paragraph(idx), left_cm=params["value_cm"], first_line_cm=0)
    return [{"paragraph": i} for i in params["paragraphs"]]


def format_small_text(ctx, params):
    """Fonte 10/11 (mantém se já estiver) e espaçamento simples."""
    keep = set(params.get("keep_sizes", []))
    for idx in params["paragraphs"]:
        p = ctx.paragraph(idx)
        _set_spacing_line(p, 1.0)
        for r in _text_runs(p):
            current = ctx.resolver.run_props(r, p)
            if current["vert_align"] in ("superscript", "subscript"):
                continue
            if current["size_pt"] not in keep:
                _set_size(r, params["size_pt"])
    return [{"paragraph": i} for i in params["paragraphs"]]


def format_heading(ctx, params):
    for idx in params["paragraphs"]:
        p = ctx.paragraph(idx)
        for r in _text_runs(p):
            if params.get("size_pt"):
                _set_size(r, params["size_pt"])
            if params.get("bold") is not None:
                _set_toggle(r, "b", params["bold"])
                _set_toggle(r, "bCs", params["bold"])
            if params.get("caps"):
                _set_toggle(r, "caps", True)
        _set_indent(p, left_cm=0, first_line_cm=0)
    return [{"paragraph": i} for i in params["paragraphs"]]


def format_long_quote(ctx, params):
    keep = set(params.get("keep_sizes", []))
    for idx in params["paragraphs"]:
        p = ctx.paragraph(idx)
        _set_indent(p, left_cm=params["left_cm"], first_line_cm=0)
        _set_spacing_line(p, 1.0)
        for r in _text_runs(p):
            current = ctx.resolver.run_props(r, p)
            if current["vert_align"] in ("superscript", "subscript"):
                continue
            if current["size_pt"] not in keep:
                _set_size(r, params["size_pt"])
    return [{"paragraph": i} for i in params["paragraphs"]]


def format_reference(ctx, params):
    for idx in params["paragraphs"]:
        p = ctx.paragraph(idx)
        _set_jc(p, "left")
        _set_spacing_line(p, 1.0)
    return [{"paragraph": i} for i in params["paragraphs"]]


FIXERS = {
    "set_left_indent": set_left_indent,
    "format_small_text": format_small_text,
    "set_paragraph_gap": set_paragraph_gap,
    "set_page_size": set_page_size,
    "set_margin": set_margin,
    "set_run_font": set_run_font,
    "set_run_size": set_run_size,
    "set_line_spacing": set_line_spacing,
    "set_alignment": set_alignment,
    "set_first_line_indent": set_first_line_indent,
    "format_heading": format_heading,
    "format_long_quote": format_long_quote,
    "format_reference": format_reference,
}
