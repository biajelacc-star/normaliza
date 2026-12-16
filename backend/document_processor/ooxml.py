"""Leitura segura de pacotes DOCX (OOXML) sem reconstruir o documento.

O pacote é mantido como um mapa nome -> bytes, na ordem original do ZIP.
Só as partes que o motor de correções altera são reserializadas; todas as
outras são copiadas byte a byte na exportação.
"""
from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass, field

from lxml import etree

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

NS = {"w": W_NS, "r": R_NS, "a": A_NS, "mc": MC_NS, "wp": WP_NS, "rel": PKG_REL_NS, "ct": CT_NS}


def w(tag: str) -> str:
    """Nome qualificado no namespace WordprocessingML."""
    return f"{{{W_NS}}}{tag}"


# Parser endurecido: sem entidades externas, sem rede, sem DTD.
_SAFE_PARSER = etree.XMLParser(
    resolve_entities=False,
    no_network=True,
    load_dtd=False,
    dtd_validation=False,
    huge_tree=False,
    remove_blank_text=False,
)


class OOXMLError(Exception):
    """Falha estrutural ao ler o pacote."""


def parse_xml(data: bytes) -> etree._Element:
    if b"<!DOCTYPE" in data.upper() or "<!DOCTYPE" in data.decode("utf-16", errors="ignore").upper():
        raise OOXMLError("Parte XML contém DOCTYPE; documentos Word legítimos não usam DTD.")
    try:
        return etree.fromstring(data, parser=_SAFE_PARSER)
    except etree.XMLSyntaxError as exc:  # pragma: no cover - mensagem do lxml
        raise OOXMLError(f"XML malformado: {exc}") from exc


def serialize_xml(root: etree._Element) -> bytes:
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


@dataclass
class DocxPackage:
    """Pacote DOCX em memória, preservando ordem e metadados das entradas ZIP."""

    entries: dict[str, bytes]
    infos: dict[str, zipfile.ZipInfo]
    order: list[str]
    _xml_cache: dict[str, etree._Element] = field(default_factory=dict)

    @classmethod
    def from_bytes(cls, data: bytes) -> "DocxPackage":
        try:
            zf = zipfile.ZipFile(io.BytesIO(data))
        except zipfile.BadZipFile as exc:
            raise OOXMLError("O arquivo não é um pacote ZIP/DOCX válido.") from exc
        entries: dict[str, bytes] = {}
        infos: dict[str, zipfile.ZipInfo] = {}
        order: list[str] = []
        with zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                entries[info.filename] = zf.read(info.filename)
                infos[info.filename] = info
                order.append(info.filename)
        return cls(entries=entries, infos=infos, order=order)

    def has(self, name: str) -> bool:
        return name in self.entries

    def xml(self, name: str) -> etree._Element:
        """Árvore XML de uma parte (cache por instância; use uma instância nova para editar)."""
        if name not in self._xml_cache:
            if name not in self.entries:
                raise OOXMLError(f"Parte ausente: {name}")
            self._xml_cache[name] = parse_xml(self.entries[name])
        return self._xml_cache[name]

    def rels_for(self, part_name: str) -> dict[str, dict[str, str]]:
        """Relações de uma parte: rId -> {type, target, mode}."""
        folder, _, base = part_name.rpartition("/")
        rels_name = f"{folder}/_rels/{base}.rels" if folder else f"_rels/{base}.rels"
        if rels_name not in self.entries:
            return {}
        root = parse_xml(self.entries[rels_name])
        out: dict[str, dict[str, str]] = {}
        for rel in root.findall(f"{{{PKG_REL_NS}}}Relationship"):
            out[rel.get("Id")] = {
                "type": rel.get("Type", "").rsplit("/", 1)[-1],
                "target": rel.get("Target", ""),
                "mode": rel.get("TargetMode", "Internal"),
            }
        return out

    def resolve_target(self, part_name: str, target: str) -> str:
        folder = part_name.rpartition("/")[0]
        if target.startswith("/"):
            return target.lstrip("/")
        parts = (folder.split("/") if folder else []) + target.split("/")
        stack: list[str] = []
        for p in parts:
            if p == "..":
                if stack:
                    stack.pop()
            elif p and p != ".":
                stack.append(p)
        return "/".join(stack)

    def to_bytes(self, replacements: dict[str, bytes] | None = None) -> bytes:
        """Escreve um novo ZIP, copiando partes não alteradas byte a byte e na ordem original."""
        replacements = replacements or {}
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as out:
            for name in self.order:
                info = self.infos[name]
                new_info = zipfile.ZipInfo(filename=name, date_time=info.date_time)
                new_info.compress_type = info.compress_type
                new_info.external_attr = info.external_attr
                new_info.create_system = info.create_system
                out.writestr(new_info, replacements.get(name, self.entries[name]))
        return buf.getvalue()


# ---------------------------------------------------------------------------
# Unidades
# ---------------------------------------------------------------------------
TWIPS_PER_CM = 1440 / 2.54


def twips_to_cm(value: int | float | None) -> float | None:
    return None if value is None else round(float(value) / TWIPS_PER_CM, 3)


def cm_to_twips(value: float) -> int:
    return int(round(value * TWIPS_PER_CM))


def half_points_to_pt(value: int | float | None) -> float | None:
    return None if value is None else float(value) / 2


# ---------------------------------------------------------------------------
# Ordem dos elementos filhos (o Word é sensível à sequência do schema)
# ---------------------------------------------------------------------------
PPR_ORDER = [
    "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr",
    "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap",
    "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
    "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc",
    "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
    "sectPr", "pPrChange",
]
RPR_ORDER = [
    "rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike", "dstrike", "outline",
    "shadow", "emboss", "imprint", "noProof", "snapToGrid", "vanish", "webHidden", "color", "spacing",
    "w", "kern", "position", "sz", "szCs", "highlight", "u", "effect", "bdr", "shd", "fitText",
    "vertAlign", "rtl", "cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath", "rPrChange",
]
SECTPR_ORDER = [
    "headerReference", "footerReference", "footnotePr", "endnotePr", "type", "pgSz", "pgMar",
    "paperSrc", "pgBorders", "lnNumType", "pgNumType", "cols", "formProt", "vAlign", "noEndnote",
    "titlePg", "textDirection", "bidi", "rtlGutter", "docGrid", "printerSettings", "sectPrChange",
]


def get_or_create(parent: etree._Element, local: str, order: list[str]) -> etree._Element:
    """Retorna o filho w:<local>, criando-o na posição exigida pelo schema."""
    existing = parent.find(w(local))
    if existing is not None:
        return existing
    new = etree.Element(w(local))
    rank = order.index(local) if local in order else len(order)
    for idx, child in enumerate(parent):
        name = etree.QName(child).localname if isinstance(child.tag, str) else None
        if name in order and order.index(name) > rank:
            parent.insert(idx, new)
            return new
    parent.append(new)
    return new


def ensure_ppr(p: etree._Element) -> etree._Element:
    ppr = p.find(w("pPr"))
    if ppr is None:
        ppr = etree.Element(w("pPr"))
        p.insert(0, ppr)
    return ppr


def ensure_rpr(r: etree._Element) -> etree._Element:
    rpr = r.find(w("rPr"))
    if rpr is None:
        rpr = etree.Element(w("rPr"))
        r.insert(0, rpr)
    return rpr
