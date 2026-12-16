"""O que a análise NÃO avalia, para não omitir nada em silêncio.

Cada item é um elemento presente no documento, preservado na cópia corrigida,
mas fora do alcance das verificações desta versão."""
from __future__ import annotations

from document_processor.ooxml import DocxPackage

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "dgm": "http://schemas.openxmlformats.org/drawingml/2006/diagram",
    "o": "urn:schemas-microsoft-com:office:office",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
}


def _count(root, xpath: str) -> int:
    return len(root.xpath(xpath, namespaces=NS))


def coverage_notes(pkg: DocxPackage, structure: dict) -> list[dict]:
    doc = pkg.xml("word/document.xml")
    roles = structure.get("roles", {})
    inv = structure.get("inventory", {})
    items = [
        ("heading_like", roles.get("heading_like", 0), "título(s) provável(is) sem estilo de título",
         "não são avaliados pelas regras de título nem entram no sumário automático; aplique o estilo Título 1 ou Título 2 e analise de novo"),
        ("textbox", roles.get("textbox", 0), "parágrafo(s) em caixas de texto", "não são avaliados pelas regras de texto"),
        ("table_cell", roles.get("table_cell", 0), "parágrafo(s) dentro de tabelas", "a formatação interna das tabelas não é avaliada"),
        ("equation", _count(doc, "//m:oMath[not(ancestor::m:oMath)]"), "equação(ões)", "não são avaliadas"),
        ("smartart", _count(doc, "//dgm:relIds"), "SmartArt", "não é avaliado"),
        ("chart", _count(doc, "//c:chart"), "gráfico(s) do Word", "não são avaliados"),
        ("ole", _count(doc, "//o:OLEObject"), "objeto(s) incorporado(s) (OLE)", "não são avaliados"),
        ("content_control", _count(doc, "//w:sdt"), "controle(s) de conteúdo", "o conteúdo é lido, mas a estrutura do controle não é avaliada"),
        ("endnote", inv.get("endnotes", 0) or 0, "nota(s) de fim", "não são avaliadas (só as notas de rodapé)"),
        ("tracked_change", inv.get("tracked_changes", 0) or 0, "alteração(ões) controlada(s) pendente(s)",
         "o texto é avaliado como está; parágrafos com formatação controlada pendente não recebem correção"),
    ]
    return [
        {"kind": kind, "count": n, "text": f"{n} {label}: {effect}. Tudo é preservado na cópia corrigida."}
        for kind, n, label, effect in items if n
    ]
