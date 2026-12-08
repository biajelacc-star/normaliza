"""Resolução da formatação efetiva de parágrafos e runs.

Ordem de precedência implementada (simplificada a partir da ECMA-376):
  parágrafo: pPr direto -> cadeia do estilo de parágrafo -> docDefaults
  run:       rPr direto -> cadeia do estilo de caractere -> cadeia do estilo
             de parágrafo -> docDefaults
Propriedades de numeração e estilos de tabela não entram nesta versão; por
isso itens de lista e células de tabela são excluídos das regras de recuo.
"""
from __future__ import annotations

from typing import Callable, Optional

from lxml import etree

from .ooxml import A_NS, DocxPackage, w

DEFAULT_SIZE_PT = 10.0
DEFAULT_FONT = "Times New Roman"
TRUE_VALUES = {None, "1", "true", "on"}


def _attr(el: Optional[etree._Element], name: str) -> Optional[str]:
    if el is None:
        return None
    return el.get(w(name))


def toggle(el: Optional[etree._Element]) -> Optional[bool]:
    if el is None:
        return None
    return el.get(w("val")) in TRUE_VALUES


class StyleResolver:
    def __init__(self, pkg: DocxPackage):
        self.styles: dict[str, etree._Element] = {}
        self.default_para_style: Optional[str] = None
        self.default_char_style: Optional[str] = None
        self.doc_ppr: Optional[etree._Element] = None
        self.doc_rpr: Optional[etree._Element] = None
        self.theme_fonts = {"minor": None, "major": None}

        if pkg.has("word/styles.xml"):
            root = pkg.xml("word/styles.xml")
            dd = root.find(w("docDefaults"))
            if dd is not None:
                self.doc_ppr = dd.find(f"{w('pPrDefault')}/{w('pPr')}")
                self.doc_rpr = dd.find(f"{w('rPrDefault')}/{w('rPr')}")
            for st in root.findall(w("style")):
                sid = st.get(w("styleId"))
                if not sid:
                    continue
                self.styles[sid] = st
                if st.get(w("default")) in ("1", "true"):
                    if st.get(w("type")) == "paragraph":
                        self.default_para_style = sid
                    elif st.get(w("type")) == "character":
                        self.default_char_style = sid
        self._load_theme(pkg)

    # ------------------------------------------------------------------ tema
    def _load_theme(self, pkg: DocxPackage) -> None:
        rels = pkg.rels_for("word/document.xml")
        theme_part = None
        for rel in rels.values():
            if rel["type"] == "theme":
                theme_part = pkg.resolve_target("word/document.xml", rel["target"])
        if not theme_part or not pkg.has(theme_part):
            return
        root = pkg.xml(theme_part)
        for kind in ("minor", "major"):
            latin = root.find(f".//{{{A_NS}}}{kind}Font/{{{A_NS}}}latin")
            if latin is not None:
                self.theme_fonts[kind] = latin.get("typeface")

    # --------------------------------------------------------------- estilos
    def style_name(self, sid: Optional[str]) -> Optional[str]:
        st = self.styles.get(sid or "")
        if st is None:
            return None
        name = st.find(w("name"))
        return name.get(w("val")) if name is not None else sid

    def chain(self, sid: Optional[str]) -> list[etree._Element]:
        out, seen = [], set()
        while sid and sid in self.styles and sid not in seen:
            seen.add(sid)
            st = self.styles[sid]
            out.append(st)
            based = st.find(w("basedOn"))
            sid = based.get(w("val")) if based is not None else None
        return out

    def para_style_id(self, p: etree._Element) -> Optional[str]:
        ppr = p.find(w("pPr"))
        ps = ppr.find(w("pStyle")) if ppr is not None else None
        return ps.get(w("val")) if ps is not None else self.default_para_style

    # ----------------------------------------------------- níveis de busca
    def _ppr_levels(self, p: etree._Element) -> list[etree._Element]:
        levels = []
        direct = p.find(w("pPr"))
        if direct is not None:
            levels.append(direct)
        for st in self.chain(self.para_style_id(p)):
            ppr = st.find(w("pPr"))
            if ppr is not None:
                levels.append(ppr)
        if self.doc_ppr is not None:
            levels.append(self.doc_ppr)
        return levels

    def _rpr_levels(self, r: Optional[etree._Element], p: etree._Element) -> list[etree._Element]:
        levels = []
        if r is not None:
            direct = r.find(w("rPr"))
            if direct is not None:
                levels.append(direct)
                rs = direct.find(w("rStyle"))
                if rs is not None:
                    for st in self.chain(rs.get(w("val"))):
                        rpr = st.find(w("rPr"))
                        if rpr is not None:
                            levels.append(rpr)
        for st in self.chain(self.para_style_id(p)):
            rpr = st.find(w("rPr"))
            if rpr is not None:
                levels.append(rpr)
        if self.doc_rpr is not None:
            levels.append(self.doc_rpr)
        return levels

    @staticmethod
    def _first(levels: list[etree._Element], getter: Callable[[etree._Element], object]):
        for lvl in levels:
            val = getter(lvl)
            if val is not None:
                return val
        return None

    # ------------------------------------------------- propriedades de parágrafo
    def paragraph_props(self, p: etree._Element) -> dict:
        lv = self._ppr_levels(p)
        line = self._first(lv, lambda e: _attr(e.find(w("spacing")), "line"))
        rule = self._first(lv, lambda e: _attr(e.find(w("spacing")), "lineRule")) or "auto"
        before = self._first(lv, lambda e: _attr(e.find(w("spacing")), "before"))
        after = self._first(lv, lambda e: _attr(e.find(w("spacing")), "after"))
        left = self._first(lv, lambda e: _attr(e.find(w("ind")), "left") or _attr(e.find(w("ind")), "start"))

        first_line = 0
        for e in lv:
            ind = e.find(w("ind"))
            if ind is not None and (ind.get(w("firstLine")) is not None or ind.get(w("hanging")) is not None):
                if ind.get(w("hanging")) is not None:
                    first_line = -int(float(ind.get(w("hanging"))))
                else:
                    first_line = int(float(ind.get(w("firstLine"))))
                break

        jc = self._first(lv, lambda e: _attr(e.find(w("jc")), "val")) or "left"
        jc = {"start": "left", "end": "right"}.get(jc, jc)
        outline = self._first(lv, lambda e: _attr(e.find(w("outlineLvl")), "val"))
        numbered = self._first(lv, lambda e: True if e.find(w("numPr")) is not None else None) or False
        pbb = self._first(lv, lambda e: toggle(e.find(w("pageBreakBefore"))))

        if line is None:
            multiple = 1.0
        elif rule == "auto":
            multiple = round(int(float(line)) / 240, 3)
        else:
            multiple = None
        return {
            "line_twips": int(float(line)) if line is not None else None,
            "line_rule": rule,
            "line_multiple": multiple,
            "space_before_twips": int(float(before)) if before else 0,
            "space_after_twips": int(float(after)) if after else 0,
            "left_indent_twips": int(float(left)) if left else 0,
            "first_line_twips": first_line,
            "alignment": jc,
            "outline_level": int(outline) if outline is not None else None,
            "numbered": bool(numbered),
            "page_break_before": bool(pbb),
        }

    # ------------------------------------------------------ propriedades de run
    def run_props(self, r: Optional[etree._Element], p: etree._Element) -> dict:
        lv = self._rpr_levels(r, p)
        sz = self._first(lv, lambda e: _attr(e.find(w("sz")), "val"))
        font = None
        for e in lv:
            rf = e.find(w("rFonts"))
            if rf is None:
                continue
            theme = rf.get(w("asciiTheme")) or rf.get(w("hAnsiTheme"))
            if theme:
                font = self.theme_fonts["major" if theme.startswith("major") else "minor"]
                break
            if rf.get(w("ascii")) or rf.get(w("hAnsi")):
                font = rf.get(w("ascii")) or rf.get(w("hAnsi"))
                break
        bold = self._first(lv, lambda e: toggle(e.find(w("b"))))
        caps = self._first(lv, lambda e: toggle(e.find(w("caps"))))
        vert = self._first(lv, lambda e: _attr(e.find(w("vertAlign")), "val"))
        return {
            "size_pt": float(sz) / 2 if sz is not None else DEFAULT_SIZE_PT,
            "font": font or DEFAULT_FONT,
            "bold": bool(bold),
            "caps": bool(caps),
            "vert_align": vert,
        }
