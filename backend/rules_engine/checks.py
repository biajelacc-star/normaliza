"""Verificações determinísticas. Cada função recebe (regra, modelo) e devolve
ocorrências brutas. Os valores esperados vêm da regra (JSON), nunca do código.

Ocorrência bruta:
  detected: str            valor encontrado
  expected: str            valor esperado em linguagem legível
  locations: dict          {"sections": [...]} ou {"paragraphs": [...]} etc.
  explanation: str
  suggested_action: str
  fix: dict | None         {"action": ..., "params": {...}} quando automatizável
  confidence: str (opcional, sobrepõe a da regra)
  not_applicable: bool (opcional) -> a regra foi avaliada e não se aplica
"""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Callable

from document_analyzer.structure import DocumentModel, ParagraphInfo

TWIPS_PER_CM = 1440 / 2.54
ALIGN_LABEL = {"both": "justificado", "left": "à esquerda", "center": "centralizado", "right": "à direita", "distribute": "distribuído"}


def _cm(twips: int) -> float:
    return round(twips / TWIPS_PER_CM, 2)


def _fmt(n: float) -> str:
    return f"{n:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def _ploc(p: ParagraphInfo) -> dict:
    return {"index": p.index, "excerpt": p.excerpt(), "section": p.section_index + 1, "region": p.region, "page": p.page}


def _targets(model: DocumentModel, rule: dict) -> list[ParagraphInfo]:
    cond = rule.get("conditions", {})
    roles = set(cond.get("paragraph_roles", []))
    regions = set(cond.get("regions", [])) or None
    levels = set(cond.get("heading_levels", [])) or None
    out = []
    for p in model.paragraphs:
        if roles and p.role not in roles:
            continue
        if regions and p.region not in regions:
            continue
        if levels and p.heading_level not in levels:
            continue
        out.append(p)
    return out


def _group(paragraphs: list[tuple[ParagraphInfo, str]]) -> dict[str, list[ParagraphInfo]]:
    groups: dict[str, list[ParagraphInfo]] = defaultdict(list)
    for p, key in paragraphs:
        groups[key].append(p)
    return groups


def _confidence(model: DocumentModel) -> str | None:
    return None if model.landmarks.get("textual_region_confident") else "low"


def _line_label(props: dict) -> str:
    if props["line_multiple"] is None:
        return f"{props['line_rule']} {_fmt(props['line_twips'] / 20)} pt"
    return _fmt(props["line_multiple"])


# ----------------------------------------------------------------- página
def check_page_size(rule, model):
    exp = rule["expected_value"]
    tol = exp["tolerance_cm"]
    bad = []
    for s in model.sections:
        if s.orientation != "portrait" or s.width_cm is None:
            continue
        if abs(s.width_cm - exp["width_cm"]) > tol or abs(s.height_cm - exp["height_cm"]) > tol:
            bad.append(s)
    if not bad:
        return []
    groups = defaultdict(list)
    for s in bad:
        groups[f"{_fmt(s.width_cm)} × {_fmt(s.height_cm)} cm"].append(s.index)
    return [
        {
            "detected": det,
            "expected": exp["label"],
            "locations": {"sections": [i + 1 for i in idxs]},
            "explanation": "O tamanho do papel da seção difere de A4.",
            "suggested_action": "Definir papel A4 (21 × 29,7 cm) nas seções em retrato indicadas.",
            "fix": {"action": "set_page_size", "params": {"sections": idxs, "width_cm": exp["width_cm"], "height_cm": exp["height_cm"]}},
        }
        for det, idxs in groups.items()
    ]


SIDE_LABEL = {"top": "superior", "left": "esquerda", "bottom": "inferior", "right": "direita"}


def check_page_margin(rule, model):
    side = rule["params"]["side"]
    exp = rule["expected_value"]
    groups = defaultdict(list)
    for s in model.sections:
        if s.orientation != "portrait":
            continue
        val = s.margins_cm.get(side)
        if val is None or abs(val - exp["value"]) > exp["tolerance_cm"]:
            groups["não definida" if val is None else f"{_fmt(val)} cm"].append(s.index)
    return [
        {
            "detected": det,
            "expected": f"{_fmt(exp['value'])} cm",
            "locations": {"sections": [i + 1 for i in idxs]},
            "explanation": f"A margem {SIDE_LABEL[side]} difere do valor do perfil.",
            "suggested_action": f"Alterar a margem {SIDE_LABEL[side]} para {_fmt(exp['value'])} cm nas seções indicadas.",
            "fix": {"action": "set_margin", "params": {"sections": idxs, "side": side, "value_cm": exp["value"]}},
        }
        for det, idxs in groups.items()
    ]


def check_page_orientation(rule, model):
    land = [s.index for s in model.sections if s.orientation == "landscape"]
    if not land:
        return []
    return [{
        "detected": "paisagem",
        "expected": "retrato (paisagem admitida para ilustrações e tabelas)",
        "locations": {"sections": [i + 1 for i in land]},
        "explanation": "Há seções em paisagem. Isso é aceito quando a seção contém quadro, figura ou tabela que não cabe em retrato.",
        "suggested_action": "Confirmar se cada seção em paisagem contém ilustração ou tabela. O sistema não altera essas seções.",
        "fix": None,
    }]


def check_distinct_sections(rule, model):
    if len(model.sections) < 2:
        return []
    sig = defaultdict(list)
    for s in model.sections:
        key = (s.orientation, s.width_cm, s.height_cm, tuple(s.margins_cm.get(k) for k in ("top", "left", "bottom", "right")))
        sig[key].append(s.index + 1)
    if len(sig) < 2:
        return []
    return [{
        "detected": f"{len(sig)} configurações diferentes em {len(model.sections)} seções",
        "expected": "configuração coerente entre seções",
        "locations": {"sections": sorted(i for v in sig.values() for i in v)},
        "explanation": "Seções com página ou margens diferentes podem ser intencionais (paisagem, capa) ou acidentais.",
        "suggested_action": "Conferir as seções listadas. As regras de margem e papel já apontam o que diverge do perfil.",
        "fix": None,
    }]


# --------------------------------------------------------------- tipografia
def _run_filter(runs):
    return [r for r in runs if r.vert_align not in ("superscript", "subscript")]


def check_body_font_family(rule, model):
    allowed = set(rule["expected_value"]["allowed"])
    pairs = []
    allowed_seen = defaultdict(int)
    for p in _targets(model, rule):
        fonts = {r.font for r in _run_filter(p.runs)}
        for f in fonts & allowed:
            allowed_seen[f] += 1
        bad = sorted(fonts - allowed)
        if bad:
            pairs.append((p, ", ".join(bad)))
    if not pairs:
        return []
    target_font = max(allowed_seen, key=allowed_seen.get) if allowed_seen else rule["expected_value"]["default_fix"]
    out = []
    for det, ps in _group(pairs).items():
        out.append({
            "detected": det,
            "expected": " ou ".join(sorted(allowed)),
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "As Diretrizes UFMG sugerem Arial ou Times New Roman no texto. Por ser sugestão, a ocorrência é de Atenção.",
            "suggested_action": f"Aplicar {target_font} aos parágrafos indicados (fonte já predominante entre as permitidas no documento, quando houver).",
            "fix": {"action": "set_run_font", "params": {"paragraphs": [p.index for p in ps], "font": target_font}},
            "confidence": _confidence(model),
        })
    return out


def check_body_font_size(rule, model):
    exp = rule["expected_value"]["value"]
    pairs = []
    for p in _targets(model, rule):
        sizes = sorted({r.size_pt for r in _run_filter(p.runs)})
        if sizes and sizes != [exp]:
            pairs.append((p, " / ".join(f"{_fmt(s)} pt" for s in sizes)))
    return [
        {
            "detected": det,
            "expected": f"{exp} pt",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "O tamanho da fonte do texto principal difere de 12.",
            "suggested_action": f"Aplicar tamanho {exp} às letras dos parágrafos indicados (sem alterar o texto).",
            "fix": {"action": "set_run_size", "params": {"paragraphs": [p.index for p in ps], "size_pt": exp}},
            "confidence": _confidence(model),
        }
        for det, ps in _group(pairs).items()
    ]


def check_body_line_spacing(rule, model):
    exp = rule["expected_value"]["value"]
    pairs = []
    for p in _targets(model, rule):
        m = p.props["line_multiple"]
        if m is None or abs(m - exp) > 0.01:
            pairs.append((p, _line_label(p.props)))
    return [
        {
            "detected": det,
            "expected": _fmt(exp),
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "A entrelinha do texto principal difere de 1,5.",
            "suggested_action": "Definir entrelinha 1,5 nos parágrafos indicados.",
            "fix": {"action": "set_line_spacing", "params": {"paragraphs": [p.index for p in ps], "multiple": exp}},
            "confidence": _confidence(model),
        }
        for det, ps in _group(pairs).items()
    ]


def check_body_alignment(rule, model):
    exp = rule["expected_value"]["value"]
    pairs = [(p, ALIGN_LABEL.get(p.props["alignment"], p.props["alignment"])) for p in _targets(model, rule) if p.props["alignment"] != exp]
    return [
        {
            "detected": det,
            "expected": rule["expected_value"]["label"],
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "O texto principal deve ser justificado.",
            "suggested_action": "Justificar os parágrafos indicados.",
            "fix": {"action": "set_alignment", "params": {"paragraphs": [p.index for p in ps], "value": exp}},
            "confidence": _confidence(model),
        }
        for det, ps in _group(pairs).items()
    ]


def check_paragraph_separation(rule, model):
    exp = rule["expected_value"]
    tol = exp["tolerance_cm"]
    pairs = []
    for p in _targets(model, rule):
        first = _cm(p.props["first_line_twips"])
        gap = _cm(max(p.props["space_before_twips"], p.props["space_after_twips"]))
        if abs(first - exp["first_line_indent_cm"]) <= tol:
            continue
        if abs(gap - exp["space_between_cm"]) <= tol:
            continue
        pairs.append((p, f"recuo {_fmt(first)} cm, espaço {_fmt(gap)} cm"))
    return [
        {
            "detected": det,
            "expected": "recuo de 1,25 cm na primeira linha ou 1,5 cm entre parágrafos",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "O parágrafo não usa nenhum dos dois modos de separação previstos.",
            "suggested_action": "Aplicar recuo de 1,25 cm na primeira linha. Se o trabalho adota espaço entre parágrafos, rejeite e ajuste manualmente.",
            "fix": {"action": "set_first_line_indent", "params": {"paragraphs": [p.index for p in ps], "value_cm": exp["first_line_indent_cm"]}},
            "confidence": _confidence(model) or rule["confidence"],
        }
        for det, ps in _group(pairs).items()
    ]


def check_footnotes(rule, model):
    exp = rule["expected_value"]
    if not model.footnotes:
        return [{"not_applicable": True}]
    bad = []
    for fn in model.footnotes:
        size_bad = any(s not in exp["sizes_pt"] for s in fn.sizes_pt)
        spacing_bad = any(m is None or abs(m - 1.0) > 0.01 for m in fn.line_multiples)
        if size_bad or spacing_bad:
            bad.append({"id": fn.id, "excerpt": fn.text[:60], "sizes": fn.sizes_pt})
    if not bad:
        return []
    sizes = sorted({s for b in bad for s in b["sizes"]})
    return [{
        "detected": "tamanhos " + ", ".join(f"{_fmt(s)} pt" for s in sizes) + " ou entrelinha diferente de simples",
        "expected": "10 ou 11 pt, espaçamento simples",
        "locations": {"footnotes": bad},
        "explanation": "Notas de rodapé fora do tamanho ou do espaçamento previstos.",
        "suggested_action": f"Aplicar {exp['default_fix_size_pt']} pt (mantém 10 ou 11 onde já estiver) e espaçamento simples às notas indicadas. O número da nota não é alterado.",
        "fix": {"action": "format_footnotes", "params": {"footnote_ids": [b["id"] for b in bad], "size_pt": exp["default_fix_size_pt"], "keep_sizes": exp["sizes_pt"]}},
    }]


# ------------------------------------------------------------------ títulos
def check_title_primary(rule, model):
    exp = rule["expected_value"]
    pairs = []
    for p in _targets(model, rule):
        issues = []
        runs = _run_filter(p.runs)
        if any(r.size_pt != exp["size_pt"] for r in runs):
            issues.append("tamanho " + "/".join(sorted({_fmt(r.size_pt) for r in runs})))
        if not all(r.bold for r in runs):
            issues.append("sem negrito")
        letters = re.sub(r"[^A-Za-zÀ-ÿ]", "", p.text)
        if letters and letters != letters.upper() and not all(r.caps for r in runs):
            issues.append("sem caixa alta")
        if p.props["left_indent_twips"] != 0 or p.props["first_line_twips"] != 0:
            issues.append("com recuo")
        if issues:
            pairs.append((p, "; ".join(issues)))
    return [
        {
            "detected": det,
            "expected": "12 pt, caixa alta, negrito, sem recuo",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Título de seção primária fora do padrão das Diretrizes.",
            "suggested_action": "Aplicar 12 pt, negrito, caixa alta (como formatação, sem reescrever o texto) e remover recuo.",
            "fix": {"action": "format_heading", "params": {"paragraphs": [p.index for p in ps], "size_pt": 12, "bold": True, "caps": True}},
        }
        for det, ps in _group(pairs).items()
    ]


def check_title_secondary(rule, model):
    exp = rule["expected_value"]
    pairs = []
    for p in _targets(model, rule):
        issues = []
        runs = _run_filter(p.runs)
        if any(r.size_pt != exp["size_pt"] for r in runs):
            issues.append("tamanho " + "/".join(sorted({_fmt(r.size_pt) for r in runs})))
        if any(r.bold for r in runs):
            issues.append("em negrito")
        if p.props["left_indent_twips"] != 0 or p.props["first_line_twips"] != 0:
            issues.append("com recuo")
        if issues:
            pairs.append((p, "; ".join(issues)))
    return [
        {
            "detected": det,
            "expected": "12 pt, sem negrito, sem recuo",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Título de seção secundária (ou seguinte) fora do padrão das Diretrizes.",
            "suggested_action": "Aplicar 12 pt, remover negrito e recuo.",
            "fix": {"action": "format_heading", "params": {"paragraphs": [p.index for p in ps], "size_pt": 12, "bold": False, "caps": None}},
        }
        for det, ps in _group(pairs).items()
    ]


def check_title_secondary_case(rule, model):
    ps = []
    for p in _targets(model, rule):
        words = re.findall(r"[A-Za-zÀ-ÿ]{3,}", re.sub(r"^\s*[\d.]+\s*", "", p.text))
        if len(words) >= 2 and all(wd == wd.upper() for wd in words):
            ps.append(p)
        elif any(r.caps for r in p.runs):
            ps.append(p)
    if not ps:
        return []
    return [{
        "detected": "título secundário todo em maiúsculas",
        "expected": "minúsculas, exceto a primeira letra (e nomes próprios)",
        "locations": {"paragraphs": [_ploc(p) for p in ps]},
        "explanation": "Títulos secundários devem ter só a inicial maiúscula. Corrigir exige reescrever o texto, por isso o sistema apenas sinaliza.",
        "suggested_action": "Revisar a grafia do título manualmente, preservando nomes próprios e siglas.",
        "fix": None,
    }]


# ------------------------------------------------------------------ citações
def check_long_quote(rule, model):
    exp = rule["expected_value"]
    pairs = []
    for p in _targets(model, rule):
        issues = []
        left = _cm(p.props["left_indent_twips"])
        if abs(left - exp["left_indent_cm"]) > exp["tolerance_cm"]:
            issues.append(f"recuo {_fmt(left)} cm")
        sizes = sorted({r.size_pt for r in _run_filter(p.runs)})
        if any(s not in exp["sizes_pt"] for s in sizes):
            issues.append("tamanho " + "/".join(_fmt(s) for s in sizes) + " pt")
        m = p.props["line_multiple"]
        if m is None or abs(m - 1.0) > 0.01:
            issues.append("entrelinha " + _line_label(p.props))
        if issues:
            pairs.append((p, "; ".join(issues)))
    return [
        {
            "detected": det,
            "expected": "recuo de 4 cm, 10 ou 11 pt, espaçamento simples",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Parágrafo identificado como citação longa (por estilo ou recuo) fora do padrão. Confirme que é mesmo uma citação com mais de três linhas.",
            "suggested_action": f"Aplicar recuo de 4 cm, tamanho {exp['default_fix_size_pt']} pt (mantém 10 ou 11 se já estiver) e espaçamento simples.",
            "fix": {"action": "format_long_quote", "params": {"paragraphs": [p.index for p in ps], "left_cm": exp["left_indent_cm"], "size_pt": exp["default_fix_size_pt"], "keep_sizes": exp["sizes_pt"]}},
        }
        for det, ps in _group(pairs).items()
    ]


# ------------------------------------------------------------------ paginação
def check_page_field(rule, model):
    if not model.headers:
        return [{
            "detected": "nenhum cabeçalho com numeração",
            "expected": "campo PAGE no cabeçalho, à direita",
            "locations": {"document": True},
            "explanation": "Não foi encontrado cabeçalho com número de página automático.",
            "suggested_action": "Inserir número de página no cabeçalho (Inserir > Número de página > Início da página, à direita) a partir da Introdução, usando quebras de seção.",
            "fix": None,
        }]
    out = []
    with_field = [h for h in model.headers if h.has_page_field]
    fixed = [h for h in model.headers if h.fixed_number_text and not h.has_page_field]
    if not with_field:
        out.append({
            "detected": "cabeçalho sem campo PAGE",
            "expected": "campo PAGE no cabeçalho, à direita",
            "locations": {"headers": [h.part for h in model.headers]},
            "explanation": "Os cabeçalhos não têm número de página automático.",
            "suggested_action": "Inserir número de página automático no cabeçalho.",
            "fix": None,
        })
    misaligned = [h for h in with_field if h.page_field_alignment not in ("right",)]
    if misaligned:
        out.append({
            "detected": "número alinhado " + ", ".join(sorted({ALIGN_LABEL.get(h.page_field_alignment or "left", h.page_field_alignment or "?") for h in misaligned})),
            "expected": "canto superior direito",
            "locations": {"headers": [h.part for h in misaligned]},
            "explanation": "O campo de número de página não está alinhado à direita.",
            "suggested_action": "Alinhar o número de página à direita no cabeçalho.",
            "fix": None,
        })
    if fixed:
        out.append({
            "detected": "número de página digitado como texto",
            "expected": "campo automático PAGE",
            "locations": {"headers": [h.part for h in fixed]},
            "explanation": "Número digitado manualmente não acompanha a paginação real.",
            "suggested_action": "Substituir o número digitado por um campo automático de página.",
            "fix": None,
        })
    out.append({
        "detected": "não verificável sem renderização",
        "expected": "contagem desde a folha de rosto; número visível a partir da Introdução",
        "locations": {"document": True},
        "explanation": "A página em que o número começa a aparecer depende da renderização e das quebras de seção.",
        "suggested_action": "Conferir no PDF exportado se o número aparece só a partir da Introdução.",
        "fix": None,
        "severity": "attention",
        "unverifiable": True,
    })
    return out


# ----------------------------------------------------------------- estrutura
def check_landmarks(rule, model):
    lm = model.landmarks
    missing = [n for n, k in (("INTRODUÇÃO", "introducao"), ("REFERÊNCIAS", "referencias")) if lm.get(k) is None]
    if not missing:
        return []
    return [{
        "detected": "não encontrado: " + ", ".join(missing),
        "expected": "títulos INTRODUÇÃO e REFERÊNCIAS marcados com estilo de título",
        "locations": {"document": True},
        "explanation": "Sem esses marcos, o sistema não delimita com segurança a parte textual; regras do texto principal ficam com confiança baixa.",
        "suggested_action": "Aplicar o estilo \"Título 1\" aos títulos INTRODUÇÃO e REFERÊNCIAS e analisar de novo.",
        "fix": None,
    }]


def check_catalog_card(rule, model):
    return [{
        "detected": "requisito dependente do curso",
        "expected": "consultar a regra do curso",
        "locations": {"document": True},
        "explanation": "As Diretrizes UFMG exigem ficha catalográfica para teses e dissertações e remetem monografias às normas de cada curso.",
        "suggested_action": "Confirmar com o colegiado ou a biblioteca da sua unidade se o TCC precisa de ficha catalográfica.",
        "fix": None,
        "unverifiable": True,
    }]


# --------------------------------------------------------------- referências
def check_references_layout(rule, model):
    targets = _targets(model, rule)
    if not targets:
        return [{"not_applicable": True}]
    pairs = []
    for p in targets:
        issues = []
        if p.props["alignment"] != "left":
            issues.append(ALIGN_LABEL.get(p.props["alignment"], p.props["alignment"]))
        m = p.props["line_multiple"]
        if m is None or abs(m - 1.0) > 0.01:
            issues.append("entrelinha " + _line_label(p.props))
        if issues:
            pairs.append((p, "; ".join(issues)))
    return [
        {
            "detected": det,
            "expected": "alinhadas à esquerda, espaçamento simples",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "A apresentação da lista de referências difere das Diretrizes.",
            "suggested_action": "Alinhar à esquerda e aplicar espaçamento simples (o texto das referências não é alterado).",
            "fix": {"action": "format_reference", "params": {"paragraphs": [p.index for p in ps]}},
        }
        for det, ps in _group(pairs).items()
    ]


# ------------------------------------------------- seção primária em nova página
def _starts_new_page(model: DocumentModel, p: ParagraphInfo) -> bool:
    if p.props.get("page_break_before") or p.page_break or p.index == 0:
        return True
    paras = model.paragraphs
    j = p.index - 1
    while j >= 0:
        prev = paras[j]
        if prev.in_textbox or prev.in_table:
            j -= 1
            continue
        if prev.section_index < p.section_index:
            sec = model.sections[p.section_index]
            return sec.start_type != "continuous"
        if prev.page_break:
            return True
        if prev.text.strip() or prev.has_drawing:
            return False
        j -= 1
    return True  # nada antes: primeira página


def check_primary_new_page(rule, model):
    ps = [p for p in _targets(model, rule) if not _starts_new_page(model, p)]
    if not ps:
        return []
    return [{
        "detected": "título primário na mesma página do conteúdo anterior",
        "expected": "seção primária iniciando em nova página",
        "locations": {"paragraphs": [_ploc(p) for p in ps]},
        "explanation": "A NBR 14724:2024 determina que seções primárias comecem em nova página. Não foi encontrada quebra de página, quebra de seção nem a opção \"quebra de página antes\" nesses títulos.",
        "suggested_action": "Ativar \"Quebra de página antes\" nos títulos indicados (formatação de parágrafo; o texto não muda).",
        "fix": {"action": "set_page_break_before", "params": {"paragraphs": [p.index for p in ps]}},
    }]


# ------------------------------------------------------------------- sumário
TOC_PAGE_RE = re.compile(r"[\s.·…_\-]*\d+\s*$")


def _toc_entry_title(text: str) -> str:
    t = text.rstrip()
    if "\t" in t:
        head, _, tail = t.rpartition("\t")
        if tail.strip().isdigit() or not tail.strip():
            t = head
    else:
        t = TOC_PAGE_RE.sub("", t)
    return re.sub(r"[\s.·…_]+$", "", t).strip()


def check_toc(rule, model):
    from document_analyzer.structure import normalize_title

    headings = [p for p in model.paragraphs if p.role == "heading" and p.region in ("textual", "posttextual") and (p.heading_level or 9) <= rule["params"]["max_level"]]
    if len([h for h in headings if h.heading_level == 1]) < 2:
        return [{"not_applicable": True}]
    entries = [p for p in model.paragraphs if p.role == "toc"]
    from_field = any(p.in_toc_field for p in entries)
    toc_heading = next((p for p in model.paragraphs if p.role == "heading" and normalize_title(p.text) == "SUMARIO"), None)
    out = []
    if not entries and toc_heading is not None:
        # sumário digitado: parágrafos entre o título SUMÁRIO e o próximo título
        nxt = next((p.index for p in model.paragraphs if p.index > toc_heading.index and p.role == "heading"), len(model.paragraphs))
        entries = [p for p in model.paragraphs[toc_heading.index + 1:nxt] if p.text.strip() and not p.in_table]
    if not entries:
        return [{
            "detected": "sumário não encontrado",
            "expected": "sumário com as seções e a página de cada uma",
            "locations": {"document": True},
            "explanation": "Não foi encontrado campo de sumário nem título SUMÁRIO com entradas.",
            "suggested_action": "Inserir sumário automático do Word (Referências > Sumário) depois dos elementos pré-textuais.",
            "fix": None,
        }]
    if not from_field:
        out.append({
            "detected": "sumário digitado manualmente",
            "expected": "sumário automático, atualizável",
            "locations": {"paragraphs": [_ploc(p) for p in entries]},
            "explanation": "Sumário digitado não acompanha mudanças de título e de página.",
            "suggested_action": "Substituir por sumário automático do Word, gerado a partir dos estilos de título.",
            "fix": None,
            "severity": "suggestion",
        })
    toc_titles = [normalize_title(_toc_entry_title(p.text)) for p in entries]
    head_titles = [normalize_title(h.text) for h in headings]
    missing = [h for h, t in zip(headings, head_titles) if t not in toc_titles]
    extra = [p for p, t in zip(entries, toc_titles) if t and t not in head_titles and t not in {normalize_title(x.text) for x in model.paragraphs if x.role == "heading"}]
    matched = [t for t in toc_titles if t in head_titles]
    order_ok = matched == [t for t in head_titles if t in matched]
    if missing or extra or not order_ok:
        parts = []
        if missing:
            parts.append(f"{len(missing)} título(s) ausente(s)")
        if extra:
            parts.append(f"{len(extra)} entrada(s) sem título correspondente")
        if not order_ok:
            parts.append("ordem diferente da do texto")
        locs = [_ploc(h) for h in missing] + [_ploc(p) for p in extra]
        out.append({
            "detected": "; ".join(parts),
            "expected": "mesmos títulos, na mesma ordem e grafia do texto",
            "locations": {"paragraphs": locs} if locs else {"document": True},
            "explanation": "O sumário diverge dos títulos do documento. Em sumário automático, isso costuma significar que o campo não foi atualizado.",
            "suggested_action": "No Word: clicar no sumário > Atualizar sumário > Atualizar o índice inteiro. Se persistir, conferir o estilo dos títulos listados.",
            "fix": None,
        })
    return out


# ------------------------------------------------------- natureza do trabalho
def check_nature_note(rule, model):
    exp = rule["expected_value"]
    targets = _targets(model, rule)
    if not targets:
        return [{"not_applicable": True}]
    pairs = []
    for p in targets:
        issues = []
        left = _cm(p.props["left_indent_twips"])
        if abs(left - exp["left_indent_cm"]) > exp["tolerance_cm"]:
            issues.append(f"recuo {_fmt(left)} cm")
        sizes = sorted({r.size_pt for r in _run_filter(p.runs)})
        if any(s not in exp["sizes_pt"] for s in sizes):
            issues.append("tamanho " + "/".join(_fmt(s) for s in sizes) + " pt")
        m = p.props["line_multiple"]
        if m is None or abs(m - 1.0) > 0.01:
            issues.append("entrelinha " + _line_label(p.props))
        if p.props["alignment"] != "both":
            issues.append(ALIGN_LABEL.get(p.props["alignment"], p.props["alignment"]))
        if issues:
            pairs.append((p, "; ".join(issues)))
    return [
        {
            "detected": det,
            "expected": "recuo de 8 cm à esquerda, 10 pt, espaço simples, justificado",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Parágrafo identificado como natureza do trabalho na folha de rosto (\"… apresentado ao…\"). Confirme a identificação.",
            "suggested_action": "Aplicar recuo de 8 cm, tamanho 10, espaço simples e alinhamento justificado.",
            "fix": {"action": "format_nature_note", "params": {"paragraphs": [p.index for p in ps], "left_cm": exp["left_indent_cm"], "size_pt": exp["sizes_pt"][0]}},
        }
        for det, ps in _group(pairs).items()
    ]


CHECKS: dict[str, Callable] = {
    "title.primary_new_page": check_primary_new_page,
    "toc.consistency": check_toc,
    "structure.nature_note": check_nature_note,
    "page.size": check_page_size,
    "page.margin": check_page_margin,
    "page.orientation": check_page_orientation,
    "page.distinct_sections": check_distinct_sections,
    "body.font_family": check_body_font_family,
    "body.font_size": check_body_font_size,
    "body.line_spacing": check_body_line_spacing,
    "body.alignment": check_body_alignment,
    "body.paragraph_separation": check_paragraph_separation,
    "footnotes.format": check_footnotes,
    "title.primary": check_title_primary,
    "title.secondary": check_title_secondary,
    "title.secondary_case": check_title_secondary_case,
    "long_quote.format": check_long_quote,
    "pagination.page_field": check_page_field,
    "structure.landmarks": check_landmarks,
    "structure.catalog_card_notice": check_catalog_card,
    "references.layout": check_references_layout,
}
