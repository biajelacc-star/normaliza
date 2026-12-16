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
    in_toc_field: bool = False   # dentro do campo de sumário (TOC), qualquer que seja o estilo
    role: str = "other"
    region: str = "unknown"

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
    footer_refs: list[dict] = field(default_factory=list)
    break_type: str = "nextPage"  # como a seção começa: nextPage, continuous, evenPage, oddPage
    first_paragraph: Optional[int] = None
    last_paragraph: Optional[int] = None


@dataclass
class HeaderInfo:
    part: str
    kind: str
    has_page_field: bool
    page_field_alignment: Optional[str]
    fixed_number_text: bool
    section_indexes: list[int] = field(default_factory=list)
    zone: str = "header"                 # header ou footer
    page_field_sizes: list = field(default_factory=list)   # tamanhos (pt) do número gerado pelo campo PAGE
    page_field_format: Optional[str] = None                # chave de formato do campo (\* ROMAN etc.), se houver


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
    footers: list[HeaderInfo] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "sections": [asdict(s) for s in self.sections],
            "headers": [asdict(h) for h in self.headers],
            "footers": [asdict(h) for h in self.footers],
            "footnotes": [{"id": f.id, "excerpt": f.text[:60], "sizes_pt": f.sizes_pt} for f in self.footnotes],
            "inventory": self.inventory,
            "landmarks": self.landmarks,
            "styles_used": self.styles_used,
            "outline": [
                {"index": p.index, "level": p.heading_level, "text": p.excerpt(90), "region": p.region,
                 "styled": p.role == "heading"}
                for p in self.paragraphs
                if p.role in ("heading", "heading_like")
            ],
            "roles": _count([p.role for p in self.paragraphs]),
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
    frefs = [
        {"type": h.get(w("type")) or "default", "rid": h.get(f"{{{NS['r']}}}id")}
        for h in sp.findall(w("footerReference"))
    ]
    stype = sp.find(w("type"))
    pnt = sp.find(w("pgNumType"))
    start = pnt.get(w("start")) if pnt is not None else None
    return SectionInfo(
        index=idx,
        width_cm=twips_to_cm(wid),
        height_cm=twips_to_cm(hei),
        orientation=orient,
        margins_cm=margins,
        header_refs=refs,
        page_number_format=(pnt.get(w("fmt")) if pnt is not None else None),
        page_number_start=int(start) if start else None,
        title_page=sp.find(w("titlePg")) is not None and (sp.find(w("titlePg")).get(w("val")) in (None, "1", "true")),
        footer_refs=frefs,
        break_type=(stype.get(w("val")) if stype is not None else None) or "nextPage",
    )


_FORMAT_SWITCH = re.compile(r"\\\*\s*(ROMAN|roman|ALPHABETIC|alphabetic|Arabic|ARABIC|CardText|Ordinal|OrdText)")


def _mark_toc_field(body, paragraphs: list) -> None:
    """Marca os parágrafos que estão dentro de um campo TOC (inclusive com campos aninhados)."""
    stack: list[str] = []
    for info, p in zip(paragraphs, iter_body_paragraphs(body)):
        touched = any(kind == "TOC" for kind in stack)
        for el in p.iter(w("fldChar"), w("instrText")):
            if el.tag == w("fldChar"):
                kind = el.get(w("fldCharType"))
                if kind == "begin":
                    stack.append("")
                elif kind == "end" and stack:
                    stack.pop()
            elif stack and not stack[-1]:
                code = (el.text or "").strip().split()
                stack[-1] = code[0].upper() if code else ""
            touched = touched or any(k == "TOC" for k in stack)
        info.in_toc_field = touched


def _analyze_header(pkg: DocxPackage, resolver: StyleResolver, part: str, kind: str, zone: str = "header") -> HeaderInfo:
    root = pkg.xml(part)
    has_field, align, fixed = False, None, False
    sizes: set = set()
    fmt = None
    for p in root.iter(w("p")):
        instr = " ".join((t.text or "") for t in p.iter(w("instrText")))
        simple = " ".join(fs.get(w("instr"), "") for fs in p.iter(w("fldSimple")))
        codes = f"{instr} {simple}".upper().split()
        if "PAGE" in codes:
            has_field = True
            align = resolver.paragraph_props(p)["alignment"]
            m = _FORMAT_SWITCH.search(f"{instr} {simple}")
            fmt = fmt or (m.group(1) if m else None)
            # Tamanho do número exibido. O campo PAGE muitas vezes não tem
            # w:t com o resultado (begin/instr/end no mesmo run, como no
            # arquivo diferente de 2026-12-16): o tamanho está no run do
            # campo. Runs de texto comum do mesmo parágrafo também contam,
            # pois é a formatação que o número herda ao renderizar.
            for r in p.iter(w("r")):
                has_text = r.find(w("t")) is not None and (r.find(w("t")).text or "").strip()
                has_field = any(r.find(w(tag)) is not None for tag in ("fldChar", "instrText"))
                # Run de campo sem tamanho próprio herdaria o padrão e
                # poluiria a leitura; só conta com sz explícito no run.
                explicit_size = r.find(f"{w('rPr')}/{w('sz')}") is not None
                if has_text or (has_field and explicit_size):
                    sizes.add(resolver.run_props(r, p)["size_pt"])
        elif re.fullmatch(r"\s*\d{1,4}\s*", paragraph_text(p) or "x"):
            fixed = True
    return HeaderInfo(part=part, kind=kind, has_page_field=has_field, page_field_alignment=align, fixed_number_text=fixed,
                      zone=zone, page_field_sizes=sorted(s for s in sizes if s is not None), page_field_format=fmt)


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
    for idx, p in enumerate(iter_body_paragraphs(body)):
        in_textbox = _has_ancestor(p, textbox_tags)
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
        )
        paragraphs.append(info)
        sec = sections[info.section_index] if sections else None
        if sec is not None:
            if sec.first_paragraph is None:
                sec.first_paragraph = idx
            sec.last_paragraph = idx
        if not in_textbox and p.find(f"{w('pPr')}/{w('sectPr')}") is not None:
            section_idx += 1

    _mark_toc_field(body, paragraphs)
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
    footers: dict[str, HeaderInfo] = {}
    for sec in sections:
        for ref in sec.footer_refs:
            rel = rels.get(ref["rid"])
            if not rel:
                continue
            part = pkg.resolve_target("word/document.xml", rel["target"])
            if not pkg.has(part):
                continue
            if part not in footers:
                footers[part] = _analyze_header(pkg, resolver, part, ref["type"], zone="footer")
            footers[part].section_indexes.append(sec.index)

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
        "footers": len(footers),
        "page_breaks": sum(1 for b in body.iter(w("br")) if b.get(w("type")) == "page")
        + sum(1 for p in paragraphs if p.props.get("page_break_before")),
        "section_breaks": {kind: sum(1 for s in sections[1:] if s.break_type == kind) for kind in
                           sorted({s.break_type for s in sections[1:]})},
        "landscape_sections": sum(1 for s in sections if s.orientation == "landscape"),
    }
    landmarks = _landmarks(paragraphs)
    styles_used = sorted({p.style_name or p.style_id or "?" for p in paragraphs})
    return DocumentModel(sections, paragraphs, list(headers.values()), footnotes, inventory, landmarks, styles_used,
                         footers=list(footers.values()))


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


NUMBERED_HEADING_RE = re.compile(r"^\s*(\d+(?:\.\d+)*)\.?\s+\S")


def _heading_like_level(p: ParagraphInfo) -> Optional[int]:
    """Título provável formatado na mão, sem estilo de título.

    Sem isto, um "2 METODOLOGIA" em negrito e fonte maior cai como corpo de
    texto e recebe ocorrência (e até correção) de parágrafo comum, o que
    destruiria o título. A detecção é conservadora: texto curto, sem ponto
    final, numerado ou em caixa alta, com negrito, caixa alta ou fonte maior.
    Não vira título de verdade: as regras de título continuam só nos estilos,
    e a limitação é declarada na análise (coverage.py)."""
    text = p.text.strip()
    if not 3 <= len(text) <= 90 or text[-1] in ".;:,":
        return None
    if p.region not in ("textual", "posttextual"):
        return None
    letters = [c for c in text if c.isalpha()]
    if len(letters) < 3:
        return None
    caps = sum(c.isupper() for c in letters) / len(letters) >= 0.8
    bold = any(r.bold for r in p.runs if r.text.strip())
    big = max((r.size_pt for r in p.runs if r.text.strip()), default=0) >= 13
    numbered = NUMBERED_HEADING_RE.match(text)
    if numbered and (bold or caps or big):
        return numbered.group(1).count(".") + 1
    if caps and (bold or big):
        return 1
    return None


def _is_free_caption(p: ParagraphInfo, prev: Optional[ParagraphInfo], nxt: Optional[ParagraphInfo]) -> bool:
    """Legenda livre, sem "Figura N": texto curto e centralizado colado numa
    imagem ou logo antes de uma tabela. Sem isto ela cai como corpo de texto
    e a fonte menor correta da legenda vira ocorrência de parágrafo comum."""
    text = p.text.strip()
    if not text or len(text) > 180 or p.props.get("alignment") != "center":
        return False
    near_image = any(q is not None and q.has_drawing for q in (prev, nxt))
    before_table = nxt is not None and nxt.in_table
    return near_image or before_table


_QUOTE_END_CITATION_RE = re.compile(
    r"\([^()]*,\s*(?:19|20)\d{2}[a-z]?,\s*p\.\s*\d+[^()]*\)\.?\s*$", re.IGNORECASE)


def _is_long_quote(p: ParagraphInfo) -> bool:
    """Citação longa pelo estilo, pelo recuo de 3 cm ou mais, ou pelo recuo
    errado mas reconhecível: parágrafo longo recuado com fonte menor, ou
    recuo de 2,5 cm ou mais. Recuo de 2 cm com fonte 10 escapava da regra
    de citação e caía como corpo de texto.

    Sem recuo nenhum (arquivo diferente de 2026-12-16): parágrafo textual
    longo, sem aspas, sem recuo de primeira linha e fechando com chamada
    autor-data-página. O recuo de primeira linha ausente separa a citação
    solta do parágrafo comum do corpo, que o perfil manda recuar; parágrafo
    comum longo terminando em citação, com recuo de primeira linha, não
    entra. Abaixo de 45 palavras a citação cabe em três linhas e é curta."""
    style = (p.style_name or p.style_id or "")
    if QUOTE_STYLE_RE.search(style):
        return True
    indent = p.props["left_indent_twips"]
    if indent >= 1701:  # >= 3 cm
        return True
    text = p.text.strip()
    if len(text) < 200:
        return False
    sizes = [r.size_pt for r in p.runs if r.text.strip()]
    small = bool(sizes) and max(sizes) <= 11
    if indent >= 1417 or (indent >= 850 and small):  # 2,5 cm; ou 1,5 cm com fonte menor
        return True
    first_line = p.props.get("first_line_twips") or 0
    if p.region != "textual" or first_line > 113 or len(text.split()) < 45:
        return False
    if not _QUOTE_END_CITATION_RE.search(text):
        return False
    # Rodada da tarde de 2026-12-16: citação longa entre aspas, com recuo
    # parcial de 2 cm e fonte 12, escapava. Aspas cobrindo quase todo o
    # parágrafo, fechando antes da chamada, são citação longa tentada com
    # aspas, não citação curta dentro de parágrafo comum. O controle é a
    # proporção: comentário longo com uma frase entre aspas não entra.
    quoted = re.match(r'^[“"](.+)[”"]\s*\([^()]*\)\.?\s*$', text, re.DOTALL)
    if quoted and len(quoted.group(1).split()) >= 0.8 * len(text.split()):
        return True
    if '"' in text or "“" in text:
        return False
    # Recuo parcial, de 1,5 a 2,5 cm, sem primeira linha e fechando com
    # chamada: tentativa de citação longa com recuo errado, mesmo em fonte
    # 12. Parágrafo comum recuado assim e terminando em citação é raro e a
    # ocorrência pede confirmação de que é citação com mais de três linhas.
    return indent < 1417


_TOC_ENTRY_RE = re.compile(
    r"^(?:\d+(?:\.\d+)*\.?\s+\S.*|[A-ZÀ-Þ][A-ZÀ-Þ ]{2,})"
    r"(?:[\s.·…_-]{2,}\d+|\s+\d+)?$")


def _is_toc_entry(text: str) -> bool:
    """Entrada de sumário digitado: título numerado ou em caixa alta, com ou
    sem pontilhado e número de folha, logo depois do título SUMÁRIO. Texto
    comum depois do sumário, frase com ponto final, não entra."""
    if not text or len(text) > 120 or text.endswith((".", ";", ",")):
        return False
    return bool(_TOC_ENTRY_RE.match(text.strip()))


LANDMARK_KEYS = INTRO_KEYS | REF_KEYS | {"RESUMO", "SUMARIO", "ABSTRACT"}


def _manual_landmark_key(p: ParagraphInfo, allow_plain: bool = True) -> Optional[str]:
    """Marco estrutural digitado na mão, sem estilo de título.

    Trabalho real de testadora raramente usa Título 1: RESUMO, SUMÁRIO,
    1 INTRODUÇÃO e REFERÊNCIAS vêm em negrito e caixa alta. Sem reconhecer
    esses marcos, resumo, entradas do sumário e referências caíam como
    corpo de texto e recebiam ocorrência de parágrafo comum, enquanto
    REF-001 e SUM-001 nem avaliavam (rodada da noite de 2026-12-16).
    Conservador: texto exatamente igual ao marco, sem pontilhado nem
    número de folha, em caixa alta com negrito ou fonte maior. Entrada de
    sumário "REFERÊNCIAS ........ 10" não entra. Usuário descuidado digita
    RESUMO, SUMÁRIO e REFERÊNCIAS em caixa alta sem negrito nenhum, então
    marco exato em caixa alta também entra, menos dentro do bloco do
    sumário, onde a mesma palavra é entrada, não marco (allow_plain)."""
    if p.in_table or p.in_textbox:
        return None
    key = normalize_title(p.text)
    if key not in LANDMARK_KEYS:
        return None
    letters = [c for c in p.text if c.isalpha()]
    if not letters or sum(c.isupper() for c in letters) / len(letters) < 0.8:
        return None
    bold = any(r.bold for r in p.runs if r.text.strip())
    big = max((r.size_pt for r in p.runs if r.text.strip()), default=0) >= 13
    return key if (bold or big or allow_plain) else None


def _classify(paragraphs: list[ParagraphInfo]) -> None:
    for p in paragraphs:
        p.heading_level = _heading_level(p) if p.text.strip() else None
        if p.heading_level:
            p.role = "heading"

    def is_landmark(p, keys):
        # Entrada de sumário com estilo próprio não é marco, mesmo com o
        # texto exato do título: "1 INTRODUÇÃO" no sumário não abre o texto.
        if p.in_toc_field or TOC_STYLE_RE.match((p.style_name or p.style_id or "").strip()):
            return False
        return normalize_title(p.text) in keys and (
            p.role == "heading" or _manual_landmark_key(p) in keys)

    intro = next((p.index for p in paragraphs if is_landmark(p, INTRO_KEYS)), None)
    # Referências delimitam o pós-textual mesmo sem INTRODUÇÃO marcada com
    # estilo. Antes, título de introdução sem estilo fazia a lista de
    # referências cair na região textual: REF-001 não avaliava e regras do
    # corpo apontavam as referências como parágrafo comum.
    refs = next(
        (p.index for p in paragraphs
         if (intro is None or p.index > intro) and is_landmark(p, REF_KEYS)),
        None,
    )
    first_h1 = next((p.index for p in paragraphs if p.role == "heading" and p.heading_level == 1), None)
    textual_start = intro if intro is not None else (first_h1 if first_h1 is not None else 0)

    current_heading_key = None
    in_toc_section = False
    in_pretextual_section = False
    for i, p in enumerate(paragraphs):
        prev = paragraphs[i - 1] if i else None
        nxt = paragraphs[i + 1] if i + 1 < len(paragraphs) else None
        if p.index < textual_start:
            p.region = "pretextual"
        elif refs is not None and p.index >= refs:
            p.region = "posttextual"
        else:
            p.region = "textual"
        if in_pretextual_section and p.role != "heading" and not _manual_landmark_key(p):
            # Bloco do RESUMO ou do SUMÁRIO sem INTRODUÇÃO marcada depois:
            # continua pré-textual, não vira corpo comum.
            p.region = "pretextual"
        if p.role == "heading":
            current_heading_key = normalize_title(p.text)
            in_pretextual_section = current_heading_key in ("RESUMO", "SUMARIO", "ABSTRACT")
            # Sumário digitado sem estilo nem campo (arquivo diferente de
            # 2026-12-16): as entradas vêm logo depois do título SUMÁRIO.
            in_toc_section = current_heading_key == "SUMARIO"
            if p.region == "textual" and current_heading_key.startswith(POST_PREFIXES):
                p.region = "posttextual"
            continue
        # O bloco do sumário digitado termina no marco real de introdução
        # ou referências já localizado na pré-varredura. Sem isto, título
        # digitado sem negrito depois do sumário caía como entrada dele e
        # o documento inteiro continuava pré-textual.
        if in_toc_section and p.index in (intro, refs):
            in_toc_section = False
            in_pretextual_section = False
        manual_key = None if (p.in_toc_field or TOC_STYLE_RE.match(
            (p.style_name or p.style_id or "").strip())) else _manual_landmark_key(
            p, allow_plain=not in_toc_section)
        if manual_key:
            # Marco manual delimita região como o título com estilo:
            # RESUMO e SUMÁRIO pré-textuais, INTRODUÇÃO abre o textual,
            # REFERÊNCIAS abre o pós-textual e a lista vira referência.
            p.role = "heading_like"
            p.heading_level = 1
            current_heading_key = manual_key
            in_toc_section = manual_key == "SUMARIO"
            in_pretextual_section = manual_key in ("RESUMO", "SUMARIO", "ABSTRACT")
            if manual_key in REF_KEYS:
                p.region = "posttextual"
            elif manual_key in INTRO_KEYS:
                p.region = "textual"
            elif intro is None or p.index < intro:
                p.region = "pretextual"
            continue

        style = (p.style_name or p.style_id or "")
        text = p.text.strip()
        if p.in_textbox:
            p.role = "textbox"
        elif p.in_table:
            p.role = "table_cell"
        elif p.in_toc_field or TOC_STYLE_RE.match(style.strip()) or (
            in_toc_section and _is_toc_entry(text)
        ):
            p.role = "toc"
        elif not text:
            p.role = "image_holder" if p.has_drawing else "empty"
        elif CAPTION_RE.match(text) or style.lower() in ("caption", "legenda"):
            p.role = "caption"
        elif SOURCE_RE.match(text):
            p.role = "source_note"
        elif (level := _heading_like_level(p)) is not None:
            p.role = "heading_like"
            p.heading_level = level
        elif _is_free_caption(p, prev, nxt):
            p.role = "caption"
        elif p.region == "posttextual" and current_heading_key in REF_KEYS:
            p.role = "reference"
        elif p.region == "posttextual":
            p.role = "posttextual"
        elif p.region == "pretextual":
            p.role = "pretextual"
        elif _is_long_quote(p):
            p.role = "long_quote"
        elif p.props["numbered"]:
            p.role = "list_item"
        else:
            p.role = "body"


def _landmarks(paragraphs: list[ParagraphInfo]) -> dict:
    found = {"introducao": None, "referencias": None}
    for p in paragraphs:
        if p.role not in ("heading", "heading_like"):
            continue
        key = normalize_title(p.text)
        if key in INTRO_KEYS and found["introducao"] is None:
            found["introducao"] = p.index
        if key in REF_KEYS and found["referencias"] is None:
            found["referencias"] = p.index
    found["textual_region_confident"] = found["introducao"] is not None
    return found
