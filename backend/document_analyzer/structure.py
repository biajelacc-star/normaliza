"""Leitura estrutural: seções, parágrafos classificados, inventário de objetos.

A identificação é uma sugestão para o motor de regras: cada parágrafo recebe
um papel (role) e uma região (pré-textual, textual, pós-textual). Hierarquia
de títulos vem de estilos e nível de estrutura do Word, nunca só do tamanho
da fonte.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, field
from typing import Optional

from lxml import etree

from document_processor.ooxml import MC_NS, NS, DocxPackage, twips_to_cm, w
from document_processor.styles import StyleResolver

CAPTION_RE = re.compile(
    r"^(figura|tabela|quadro|gr[aá]fico|fotografia|ilustra[cç][aã]o|mapa|desenho|diagrama|prancha)\s+\d+",
    re.IGNORECASE,
)
SOURCE_RE = re.compile(r"^fonte\s*:", re.IGNORECASE)
# Natureza do trabalho na folha de rosto ("Trabalho de Conclusão de Curso apresentado ao…")
NATURE_RE = re.compile(
    r"(trabalho de conclus|monografia|disserta[cç][aã]o|tese|relat[oó]rio)\b.{0,120}\bapresentad"
    r"|\bapresentad[oa]\b.{0,200}\b(requisito|obten[cç][aã]o|t[ií]tulo de|grau de)",
    re.IGNORECASE | re.DOTALL,
)
HEADING_STYLE_RE = re.compile(r"^(heading|t[ií]tulo|ttulo)\s*([1-9])$", re.IGNORECASE)
TOC_STYLE_RE = re.compile(r"^(toc|sum[aá]rio|sumrio)\s*\d*$|^toc heading$", re.IGNORECASE)
QUOTE_STYLE_RE = re.compile(r"cita|quote", re.IGNORECASE)
LEADING_NUM_RE = re.compile(r"^\s*\d+(\.\d+)*\.?\s+")

INTRO_KEYS = {"INTRODUCAO"}
REF_KEYS = {"REFERENCIAS", "REFERENCIAS BIBLIOGRAFICAS", "BIBLIOGRAFIA"}
POST_PREFIXES = ("APENDICE", "ANEXO", "GLOSSARIO", "INDICE")


def normalize_title(text: str) -> str:
    t = LEADING_NUM_RE.sub("", text.strip())
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip().upper()


@dataclass
class RunInfo:
    text: str
    size_pt: float
    font: str
    bold: bool
    caps: bool
    vert_align: Optional[str]


@dataclass
class ParagraphInfo:
    index: int
    text: str
    style_id: Optional[str]
    style_name: Optional[str]
    section_index: int
    in_table: bool
    in_textbox: bool
    has_drawing: bool
    props: dict
    runs: list[RunInfo] = field(default_factory=list)
    heading_level: Optional[int] = None
    role: str = "other"
    region: str = "unknown"
    page_break: bool = False          # contém quebra de página manual (w:br type=page)
    in_toc_field: bool = False        # dentro do resultado de um campo TOC ou de um controle de sumário
    page: Optional[int] = None        # página no PDF renderizado do original (1 = primeira folha)

    def excerpt(self, n: int = 70) -> str:
        t = re.sub(r"\s+", " ", self.text).strip()
        return t if len(t) <= n else t[: n - 1] + "…"


@dataclass
class SectionInfo:
    index: int
    width_cm: Optional[float]
    height_cm: Optional[float]
    orientation: str
    margins_cm: dict
    header_refs: list[dict]
    page_number_format: Optional[str]
    page_number_start: Optional[int]
    title_page: bool
    first_paragraph: Optional[int] = None
    last_paragraph: Optional[int] = None
    start_type: str = "nextPage"      # como a seção começa: nextPage, oddPage, evenPage, continuous


@dataclass
class HeaderInfo:
    part: str
    kind: str
    has_page_field: bool
    page_field_alignment: Optional[str]
    fixed_number_text: bool
    section_indexes: list[int] = field(default_factory=list)


@dataclass
class FootnoteInfo:
    id: str
    text: str
    sizes_pt: list[float]
    line_multiples: list[Optional[float]]


@dataclass
class DocumentModel:
    sections: list[SectionInfo]
    paragraphs: list[ParagraphInfo]
    headers: list[HeaderInfo]
    footnotes: list[FootnoteInfo]
    inventory: dict
    landmarks: dict
    styles_used: list[str]
    pages: Optional[int] = None
    page_mapping: Optional[dict] = None

    def to_dict(self) -> dict:
        return {
            "sections": [asdict(s) for s in self.sections],
            "headers": [asdict(h) for h in self.headers],
            "footnotes": [{"id": f.id, "excerpt": f.text[:60], "sizes_pt": f.sizes_pt} for f in self.footnotes],
            "inventory": self.inventory,
            "landmarks": self.landmarks,
            "styles_used": self.styles_used,
            "outline": [
                {"index": p.index, "level": p.heading_level, "text": p.excerpt(90), "region": p.region, "page": p.page}
                for p in self.paragraphs
                if p.role == "heading"
            ],
            "roles": _count([p.role for p in self.paragraphs]),
            "pages": self.pages,
            "page_mapping": self.page_mapping,
        }


def _count(items: list[str]) -> dict:
    out: dict[str, int] = {}
    for i in items:
        out[i] = out.get(i, 0) + 1
    return out


def _nearest_p(el: etree._Element) -> Optional[etree._Element]:
    cur = el.getparent()
    while cur is not None and cur.tag != w("p"):
        cur = cur.getparent()
    return cur


def _has_ancestor(el: etree._Element, tags: set[str]) -> bool:
    cur = el.getparent()
    while cur is not None:
        if cur.tag in tags:
            return True
        cur = cur.getparent()
    return False


def run_text(r: etree._Element) -> str:
    parts = []
    for child in r:
        if child.tag == w("t"):
            parts.append(child.text or "")
        elif child.tag == w("tab"):
            parts.append("\t")
        elif child.tag in (w("br"), w("cr")):
            parts.append("\n")
    return "".join(parts)


def own_runs(p: etree._Element) -> list[etree._Element]:
    """Runs cujo parágrafo mais próximo é p (exclui caixas de texto aninhadas)."""
    return [r for r in p.iter(w("r")) if _nearest_p(r) is p]


def paragraph_text(p: etree._Element) -> str:
    return "".join(run_text(r) for r in own_runs(p))


def iter_body_paragraphs(body: etree._Element) -> list[etree._Element]:
    """Todos os w:p do corpo em ordem. A ordem é estável e serve de identidade."""
    return list(body.iter(w("p")))


def _section_from_sectpr(idx: int, sp: etree._Element) -> SectionInfo:
    pgsz = sp.find(w("pgSz"))
    pgmar = sp.find(w("pgMar"))
    wid = int(pgsz.get(w("w"))) if pgsz is not None and pgsz.get(w("w")) else None
    hei = int(pgsz.get(w("h"))) if pgsz is not None and pgsz.get(w("h")) else None
    orient = pgsz.get(w("orient")) if pgsz is not None else None
    if not orient:
        orient = "landscape" if (wid and hei and wid > hei) else "portrait"
    margins = {}
    for side in ("top", "left", "bottom", "right", "header", "footer", "gutter"):
        v = pgmar.get(w(side)) if pgmar is not None else None
        margins[side] = twips_to_cm(abs(int(v))) if v is not None else None
    refs = [
        {"type": h.get(w("type")) or "default", "rid": h.get(f"{{{NS['r']}}}id")}
        for h in sp.findall(w("headerReference"))
    ]
    pnt = sp.find(w("pgNumType"))
    start = pnt.get(w("start")) if pnt is not None else None
    stype = sp.find(w("type"))
    return SectionInfo(
        start_type=(stype.get(w("val")) if stype is not None else None) or "nextPage",
        index=idx,
        width_cm=twips_to_cm(wid),
        height_cm=twips_to_cm(hei),
        orientation=orient,
        margins_cm=margins,
        header_refs=refs,
        page_number_format=(pnt.get(w("fmt")) if pnt is not None else None),
        page_number_start=int(start) if start else None,
        title_page=sp.find(w("titlePg")) is not None and (sp.find(w("titlePg")).get(w("val")) in (None, "1", "true")),
    )


def _analyze_header(pkg: DocxPackage, resolver: StyleResolver, part: str, kind: str) -> HeaderInfo:
    root = pkg.xml(part)
    has_field, align, fixed = False, None, False
    for p in root.iter(w("p")):
        instr = " ".join((t.text or "") for t in p.iter(w("instrText")))
        simple = " ".join(fs.get(w("instr"), "") for fs in p.iter(w("fldSimple")))
        codes = f"{instr} {simple}".upper().split()
        if "PAGE" in codes:
            has_field = True
            align = resolver.paragraph_props(p)["alignment"]
        elif re.fullmatch(r"\s*\d{1,4}\s*", paragraph_text(p) or "x"):
            fixed = True
    return HeaderInfo(part=part, kind=kind, has_page_field=has_field, page_field_alignment=align, fixed_number_text=fixed)


def analyze(pkg: DocxPackage) -> DocumentModel:
    resolver = StyleResolver(pkg)
    doc = pkg.xml("word/document.xml")
    body = doc.find(w("body"))
    if body is None:
        raise ValueError("word/document.xml sem w:body")

    # ---------------- seções ----------------
    sect_prs = []
    for p in body.iter(w("p")):
        sp = p.find(f"{w('pPr')}/{w('sectPr')}")
        if sp is not None:
            sect_prs.append(sp)
    final = body.find(w("sectPr"))
    if final is not None:
        sect_prs.append(final)
    sections = [_section_from_sectpr(i, sp) for i, sp in enumerate(sect_prs)]

    # ---------------- parágrafos ----------------
    paragraphs: list[ParagraphInfo] = []
    section_idx = 0
    textbox_tags = {w("txbxContent"), f"{{{MC_NS}}}Fallback"}
    field_stack: list[str] = []  # instruções dos campos abertos (atravessam parágrafos)
    for idx, p in enumerate(iter_body_paragraphs(body)):
        in_textbox = _has_ancestor(p, textbox_tags)
        in_toc = any("TOC" in f.upper().split() for f in field_stack) or _in_toc_sdt(p)
        page_break = False
        if not in_textbox:
            for r in own_runs(p):
                for child in r:
                    if child.tag == w("fldChar"):
                        kind = child.get(w("fldCharType"))
                        if kind == "begin":
                            field_stack.append("")
                        elif kind == "end" and field_stack:
                            field_stack.pop()
                    elif child.tag == w("instrText") and field_stack:
                        field_stack[-1] += child.text or ""
                        if "TOC" in field_stack[-1].upper().split():
                            in_toc = True
                    elif child.tag == w("br") and child.get(w("type")) == "page":
                        page_break = True
            for fs in p.iter(w("fldSimple")):
                if "TOC" in (fs.get(w("instr")) or "").upper().split():
                    in_toc = True
        in_table = _has_ancestor(p, {w("tbl")})
        sid = resolver.para_style_id(p)
        runs = []
        for r in own_runs(p):
            txt = run_text(r)
            if not txt.strip():
                continue
            rp = resolver.run_props(r, p)
            runs.append(RunInfo(text=txt, **rp))
        info = ParagraphInfo(
            index=idx,
            text=paragraph_text(p),
            style_id=sid,
            style_name=resolver.style_name(sid),
            section_index=min(section_idx, max(len(sections) - 1, 0)),
            in_table=in_table,
            in_textbox=in_textbox,
            has_drawing=any(True for _ in p.iter(w("drawing"))) or any(True for _ in p.iter(w("pict"))),
            props=resolver.paragraph_props(p),
            runs=runs,
            page_break=page_break,
            in_toc_field=in_toc,
        )
        paragraphs.append(info)
        sec = sections[info.section_index] if sections else None
        if sec is not None:
            if sec.first_paragraph is None:
                sec.first_paragraph = idx
            sec.last_paragraph = idx
        if not in_textbox and p.find(f"{w('pPr')}/{w('sectPr')}") is not None:
            section_idx += 1

    _classify(paragraphs)

    # ---------------- cabeçalhos ----------------
    rels = pkg.rels_for("word/document.xml")
    headers: dict[str, HeaderInfo] = {}
    for sec in sections:
        for ref in sec.header_refs:
            rel = rels.get(ref["rid"])
            if not rel:
                continue
            part = pkg.resolve_target("word/document.xml", rel["target"])
            if not pkg.has(part):
                continue
            if part not in headers:
                headers[part] = _analyze_header(pkg, resolver, part, ref["type"])
            headers[part].section_indexes.append(sec.index)

    # ---------------- notas de rodapé ----------------
    footnotes: list[FootnoteInfo] = []
    if pkg.has("word/footnotes.xml"):
        froot = pkg.xml("word/footnotes.xml")
        for fn in froot.findall(w("footnote")):
            if fn.get(w("type")) in ("separator", "continuationSeparator", "continuationNotice"):
                continue
            sizes, multiples, texts = [], [], []
            for p in fn.iter(w("p")):
                multiples.append(resolver.paragraph_props(p)["line_multiple"])
                for r in own_runs(p):
                    t = run_text(r)
                    if not t.strip():
                        continue
                    rp = resolver.run_props(r, p)
                    if rp["vert_align"] == "superscript":
                        continue
                    sizes.append(rp["size_pt"])
                    texts.append(t)
            footnotes.append(FootnoteInfo(id=fn.get(w("id")), text="".join(texts).strip(), sizes_pt=sorted(set(sizes)), line_multiples=multiples))

    # ---------------- inventário ----------------
    r_embed = f"{{{NS['r']}}}embed"
    inventory = {
        "paragraphs": len(paragraphs),
        "tables": sum(1 for _ in body.iter(w("tbl"))),
        "images": sum(1 for b in doc.iter(f"{{{NS['a']}}}blip") if b.get(r_embed)),
        "drawings": sum(1 for _ in body.iter(w("drawing"))),
        "footnotes": len(footnotes),
        "endnotes": _count_notes(pkg, "word/endnotes.xml", "endnote"),
        "hyperlinks": sum(1 for _ in body.iter(w("hyperlink"))),
        "fields": sum(1 for f in body.iter(w("fldChar")) if f.get(w("fldCharType")) == "begin") + sum(1 for _ in body.iter(w("fldSimple"))),
        "sections": len(sections),
        "headers": len(headers),
        "comments": pkg.has("word/comments.xml"),
        "tracked_changes": sum(1 for _ in body.iter(w("ins"))) + sum(1 for _ in body.iter(w("del"))),
        "has_toc_field": any("TOC" in (t.text or "").upper().split() for t in body.iter(w("instrText"))),
    }
    landmarks = _landmarks(paragraphs)
    styles_used = sorted({p.style_name or p.style_id or "?" for p in paragraphs})
    return DocumentModel(sections, paragraphs, list(headers.values()), footnotes, inventory, landmarks, styles_used)


def _in_toc_sdt(p: etree._Element) -> bool:
    cur = p.getparent()
    while cur is not None:
        if cur.tag == w("sdt"):
            gal = cur.find(f"{w('sdtPr')}/{w('docPartObj')}/{w('docPartGallery')}")
            if gal is not None and "contents" in (gal.get(w("val")) or "").lower():
                return True
        cur = cur.getparent()
    return False


def _count_notes(pkg: DocxPackage, part: str, tag: str) -> int:
    if not pkg.has(part):
        return 0
    return sum(1 for n in pkg.xml(part).findall(w(tag)) if not n.get(w("type")))


def _heading_level(p: ParagraphInfo) -> Optional[int]:
    if p.in_table or p.in_textbox:
        return None
    for name in (p.style_id or "", p.style_name or ""):
        m = HEADING_STYLE_RE.match(name.strip())
        if m:
            return int(m.group(2))
    lvl = p.props.get("outline_level")
    if lvl is not None and lvl < 9:
        return lvl + 1
    return None


def _classify(paragraphs: list[ParagraphInfo]) -> None:
    for p in paragraphs:
        p.heading_level = _heading_level(p) if p.text.strip() and not p.in_toc_field else None
        if p.heading_level:
            p.role = "heading"

    intro = next((p.index for p in paragraphs if p.role == "heading" and normalize_title(p.text) in INTRO_KEYS), None)
    refs = None
    if intro is not None:
        refs = next(
            (p.index for p in paragraphs if p.index > intro and p.role == "heading" and normalize_title(p.text) in REF_KEYS),
            None,
        )
    first_h1 = next((p.index for p in paragraphs if p.role == "heading" and p.heading_level == 1), None)
    textual_start = intro if intro is not None else (first_h1 if first_h1 is not None else 0)

    current_heading_key = None
    for p in paragraphs:
        if p.index < textual_start:
            p.region = "pretextual"
        elif refs is not None and p.index >= refs:
            p.region = "posttextual"
        else:
            p.region = "textual"
        if p.role == "heading":
            current_heading_key = normalize_title(p.text)
            if p.region == "textual" and current_heading_key.startswith(POST_PREFIXES):
                p.region = "posttextual"
            continue

        style = (p.style_name or p.style_id or "")
        text = p.text.strip()
        if p.in_textbox:
            p.role = "textbox"
        elif p.in_table:
            p.role = "table_cell"
        elif p.in_toc_field or TOC_STYLE_RE.match(style.strip()):
            p.role = "toc"
        elif not text:
            p.role = "image_holder" if p.has_drawing else "empty"
        elif CAPTION_RE.match(text) or style.lower() in ("caption", "legenda"):
            p.role = "caption"
        elif SOURCE_RE.match(text):
            p.role = "source_note"
        elif p.region == "posttextual" and current_heading_key in REF_KEYS:
            p.role = "reference"
        elif p.region == "posttextual":
            p.role = "posttextual"
        elif p.region == "pretextual" and NATURE_RE.search(text):
            p.role = "nature_note"
        elif p.region == "pretextual":
            p.role = "pretextual"
        elif QUOTE_STYLE_RE.search(style) or p.props["left_indent_twips"] >= 1701:  # >= 3 cm
            p.role = "long_quote"
        elif p.props["numbered"]:
            p.role = "list_item"
        else:
            p.role = "body"


def _landmarks(paragraphs: list[ParagraphInfo]) -> dict:
    found = {"introducao": None, "referencias": None}
    for p in paragraphs:
        if p.role != "heading":
            continue
        key = normalize_title(p.text)
        if key in INTRO_KEYS and found["introducao"] is None:
            found["introducao"] = p.index
        if key in REF_KEYS and found["referencias"] is None:
            found["referencias"] = p.index
    found["textual_region_confident"] = found["introducao"] is not None
    return found
