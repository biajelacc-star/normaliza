"""Localiza em que página do PDF renderizado cada parágrafo aparece.

O PDF é gerado a partir do original pelo LibreOffice. A busca é sequencial e
monotônica: cada parágrafo é procurado a partir da página do anterior, pelo
início do seu texto normalizado. Quando não é encontrado, fica sem página
(nunca se chuta um número).

A página informada é a folha física do PDF (1 = primeira folha), não o número
impresso no cabeçalho. A paginação do LibreOffice pode diferir da do Word.
"""
from __future__ import annotations

import re
import unicodedata

from .structure import DocumentModel

LOOKAHEAD_PAGES = 3
KEY_WORDS = 8


def _norm(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", t))


def assign_pages(model: DocumentModel, page_texts: list[str]) -> dict:
    """Preenche ParagraphInfo.page. Devolve estatísticas do mapeamento."""
    pages = [_norm(t) for t in page_texts]
    cur_page, cur_pos = 0, 0
    candidates = located = 0
    for p in model.paragraphs:
        if p.in_textbox or not p.text.strip():
            continue
        words = _norm(p.text).split()
        if not words:
            continue
        candidates += 1
        key = " ".join(words[:KEY_WORDS])
        found = None
        for k in range(cur_page, min(cur_page + LOOKAHEAD_PAGES + 1, len(pages))):
            start = cur_pos if k == cur_page else 0
            pos = pages[k].find(key, start)
            if pos >= 0:
                found = (k, pos)
                break
        if found is None:
            continue
        cur_page, cur_pos = found[0], found[1] + len(key)
        p.page = cur_page + 1
        located += 1
    model.pages = len(page_texts)
    model.page_mapping = {
        "paragraphs_with_text": candidates,
        "located": located,
        "note": "Página = folha do PDF renderizado pelo LibreOffice a partir do original; pode diferir do Word.",
    }
    return model.page_mapping
