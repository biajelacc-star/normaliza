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
import unicodedata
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
    return {"index": p.index, "excerpt": p.excerpt(), "section": p.section_index + 1, "region": p.region}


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
        "expected": "retrato (paisagem admitida para informação impossível de representar em retrato)",
        "locations": {"sections": [i + 1 for i in land]},
        "explanation": "Há seções em paisagem. Retrato é o padrão; paisagem pode ser usada para qualquer informação impossível de representar em retrato, não apenas quadros, figuras e tabelas.",
        "suggested_action": "Confirmar se cada seção em paisagem contém informação que não cabe em retrato. O sistema não altera essas seções.",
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


def _force_note(rule) -> str:
    """O texto da ocorrência acompanha a força declarada na regra, nunca o contrário."""
    if rule.get("normative_force") == "recommended":
        return " Por ser sugestão, a ocorrência é de Atenção."
    return ""


def _suggest(rule, action: str) -> str:
    return ("Se quiser seguir a sugestão, " + action[0].lower() + action[1:]) if rule.get("normative_force") == "recommended" else action


# --------------------------------------------------------------- tipografia
def _run_filter(runs):
    return [r for r in runs if r.vert_align not in ("superscript", "subscript")]


def _option_id(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def check_body_font_family(rule, model):
    """Arial OU Times New Roman (sugestão com alternativas).

    A correção nunca escolhe a fonte: cada fonte permitida vira uma opção e o
    usuário decide. A ordem só mostra a mais usada no documento primeiro."""
    allowed = list(rule["expected_value"]["allowed"])
    pairs = []
    allowed_seen = defaultdict(int)
    for p in _targets(model, rule):
        fonts = {r.font for r in _run_filter(p.runs)}
        for f in fonts & set(allowed):
            allowed_seen[f] += 1
        bad = sorted(fonts - set(allowed))
        if bad:
            pairs.append((p, ", ".join(bad)))
    if not pairs:
        return []
    ordered = sorted(allowed, key=lambda f: (-allowed_seen[f], allowed.index(f)))
    out = []
    for det, ps in _group(pairs).items():
        idx = [p.index for p in ps]
        out.append({
            "detected": det,
            "expected": " ou ".join(allowed),
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "As Diretrizes UFMG sugerem Arial ou Times New Roman no texto." + _force_note(rule),
            "suggested_action": "Se quiser seguir a sugestão, escolher uma das duas fontes. O sistema não escolhe por você.",
            "fix": None,
            "fix_options": [
                {"id": _option_id(font),
                 "label": font + (f" (já usada em {allowed_seen[font]} parágrafo(s) do texto)" if allowed_seen[font] else ""),
                 "fix": {"action": "set_run_font", "params": {"paragraphs": idx, "font": font}}}
                for font in ordered
            ],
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
            "expected": f"{_fmt(exp)} pt",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": f"O tamanho da fonte do texto principal difere de {_fmt(exp)}, valor previsto nas Diretrizes." + _force_note(rule),
            "suggested_action": _suggest(rule, f"Aplicar tamanho {_fmt(exp)} às letras dos parágrafos indicados (sem alterar o texto)."),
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
            "explanation": f"A entrelinha do texto principal difere de {_fmt(exp)}, valor previsto nas Diretrizes." + _force_note(rule),
            "suggested_action": _suggest(rule, f"Definir entrelinha {_fmt(exp)} nos parágrafos indicados."),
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
            "explanation": "O texto principal não está " + rule["expected_value"]["label"] + ", como preveem as Diretrizes." + _force_note(rule),
            "suggested_action": _suggest(rule, "Aplicar o alinhamento " + rule["expected_value"]["label"] + " aos parágrafos indicados."),
            "fix": {"action": "set_alignment", "params": {"paragraphs": [p.index for p in ps], "value": exp}},
            "confidence": _confidence(model),
        }
        for det, ps in _group(pairs).items()
    ]


def check_paragraph_separation(rule, model):
    """Espaço de 1,5 cm entre parágrafos OU recuo de 1,25 cm à esquerda.

    A fonte não diz se o recuo é só da primeira linha; por isso são aceitos o
    recuo da primeira linha e o recuo esquerdo do parágrafo inteiro."""
    exp = rule["expected_value"]
    tol = exp["tolerance_cm"]
    pairs = []
    for p in _targets(model, rule):
        first = _cm(p.props["first_line_twips"])
        left = _cm(p.props["left_indent_twips"])
        gap = _cm(max(p.props["space_before_twips"], p.props["space_after_twips"]))
        if abs(first - exp["left_indent_cm"]) <= tol or abs(left - exp["left_indent_cm"]) <= tol:
            continue
        if abs(gap - exp["space_between_cm"]) <= tol:
            continue
        pairs.append((p, f"recuo {_fmt(max(first, left))} cm, espaço {_fmt(gap)} cm"))
    out = []
    for det, ps in _group(pairs).items():
        idx = [p.index for p in ps]
        out.append({
            "detected": det,
            "expected": "espaço de 1,5 cm entre parágrafos ou recuo de 1,25 cm à esquerda",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "O parágrafo não usa nenhuma das duas formas de separação previstas nas Diretrizes. A fonte não especifica se o recuo é só da primeira linha.",
            "suggested_action": "Escolher a forma que o trabalho adota. O sistema não escolhe por você.",
            "fix": None,
            "fix_options": [
                {"id": "espaco", "label": "Espaço de 1,5 cm entre parágrafos, sem recuo",
                 "fix": {"action": "set_paragraph_gap", "params": {"paragraphs": idx, "gap_cm": exp["space_between_cm"]}}},
                {"id": "recuo_primeira_linha", "label": "Recuo de 1,25 cm à esquerda só na primeira linha",
                 "fix": {"action": "set_first_line_indent", "params": {"paragraphs": idx, "value_cm": exp["left_indent_cm"]}}},
                {"id": "recuo_paragrafo", "label": "Recuo de 1,25 cm à esquerda em todo o parágrafo",
                 "fix": {"action": "set_left_indent", "params": {"paragraphs": idx, "value_cm": exp["left_indent_cm"]}}},
            ],
            "confidence": _confidence(model) or rule["confidence"],
        })
    return out


def check_footnotes(rule, model):
    exp = rule["expected_value"]
    if not model.footnotes:
        return [{"not_applicable": True}]
    bad = []
    for fn in model.footnotes:
        size_bad = any(s not in exp["sizes_pt"] for s in fn.sizes_pt)
        spacing_bad = any(m is None or abs(m - exp["line_spacing"]) > 0.01 for m in fn.line_multiples)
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
        "suggested_action": "Ajustar o estilo \"Texto de nota de rodapé\" no Word para 10 ou 11 pt, espaçamento simples. Correção automática prevista para etapa posterior.",
        "fix": None,
    }]


# ------------------------------------------------------------------ títulos
def _numbered_heading(p) -> bool:
    return bool(re.match(r"^\s*\d+(?:\.\d+)*\s+\S", p.text or ""))


def check_title_primary(rule, model):
    exp = rule["expected_value"]
    pairs = []
    for p in _targets(model, rule):
        # Leitura combinada 2026-12-15: TIT-001 só vale para primária
        # numerada da parte textual. Sem indicativo numérico (REFERÊNCIAS,
        # RESUMO, SUMÁRIO, APÊNDICE, ANEXO) é categoria separada, centralizada.
        if p.region != "textual" or not _numbered_heading(p):
            continue
        issues = []
        runs = _run_filter(p.runs)
        if "size_pt" in exp and any(r.size_pt != exp["size_pt"] for r in runs):
            issues.append("tamanho " + "/".join(sorted({_fmt(r.size_pt) for r in runs})))
        if exp.get("bold") and not all(r.bold for r in runs):
            issues.append("sem negrito")
        letters = re.sub(r"[^A-Za-zÀ-ÿ]", "", p.text)
        if exp.get("caps") and letters and letters != letters.upper() and not all(r.caps for r in runs):
            issues.append("sem caixa alta")
        if p.props["left_indent_twips"] != 0 or p.props["first_line_twips"] != 0:
            issues.append("com recuo")
        if issues:
            pairs.append((p, "; ".join(issues)))
    expected = ", ".join(([f"{exp['size_pt']} pt"] if "size_pt" in exp else []) + ["caixa alta", "negrito", "sem recuo"])
    return [
        {
            "detected": det,
            "expected": expected,
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Título de seção primária fora do padrão das Diretrizes.",
            "suggested_action": "Aplicar negrito e caixa alta (como formatação, sem reescrever o texto) e remover recuo.",
            "fix": {"action": "format_heading", "params": {"paragraphs": [p.index for p in ps], "size_pt": exp.get("size_pt"), "bold": True, "caps": True}},
        }
        for det, ps in _group(pairs).items()
    ]


def check_title_secondary(rule, model):
    exp = rule["expected_value"]
    bold_pairs, indent_pairs = [], []
    for p in _targets(model, rule):
        runs = _run_filter(p.runs)
        if any(r.bold for r in runs):
            bold_pairs.append((p, "em negrito"))
        if p.props["left_indent_twips"] != 0 or p.props["first_line_twips"] != 0:
            indent_pairs.append((p, "com recuo"))
    out = []
    # Divergência real: texto da seção 2.2 pede sem negrito, Figura 1 mostra
    # com negrito. Negrito vira atenção, nunca erro, e sem correção oferecida
    # antes de conferir a exigência do curso.
    for det, ps in _group(bold_pairs).items():
        out.append({
            "detected": det,
            "expected": "sem negrito pelo texto da seção 2.2; a Figura 1 das Diretrizes mostra com negrito",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Divergência nas próprias Diretrizes UFMG: o texto da seção 2.2 pede títulos secundários a quinários sem negrito, mas o modelo gráfico da Figura 1 mostra com negrito. Por isso é atenção, não erro.",
            "suggested_action": "Confira a exigência do seu curso, unidade ou orientador antes de remover o negrito. Se o curso segue o texto da seção 2.2, remova; se segue o modelo, mantenha.",
            "severity": "attention",
            "fix": None,
        })
    for det, ps in _group(indent_pairs).items():
        out.append({
            "detected": det,
            "expected": "sem recuo, alinhado à esquerda",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Título de seção secundária a quinária com recuo. Texto e modelo das Diretrizes alinham o título à esquerda, sem recuo.",
            "suggested_action": "Remover o recuo do título (o texto, o tamanho e o negrito não mudam).",
            "severity": "error",
            "fix": {"action": "format_heading", "params": {"paragraphs": [p.index for p in ps], "size_pt": None, "bold": None, "caps": None}},
        })
    return out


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
SMALL_TEXT_LABEL = {
    "long_quote": "citação longa",
    "caption": "legenda",
    "source_note": "indicação de fonte",
}


def check_small_text(rule, model):
    """Elementos de fonte menor: 10 ou 11 e espaçamento simples (Diretrizes, seção 2.2)."""
    exp = rule["expected_value"]
    targets = _targets(model, rule)
    if not targets:
        return [{"not_applicable": True}]
    pairs = []
    for p in targets:
        issues = []
        sizes = sorted({r.size_pt for r in _run_filter(p.runs)})
        if any(s not in exp["sizes_pt"] for s in sizes):
            issues.append("tamanho " + "/".join(_fmt(s) for s in sizes) + " pt")
        m = p.props["line_multiple"]
        if m is None or abs(m - exp["line_spacing"]) > 0.01:
            issues.append("entrelinha " + _line_label(p.props))
        if issues:
            pairs.append((p, f"{SMALL_TEXT_LABEL.get(p.role, p.role)}: " + "; ".join(issues)))
    return [
        {
            "detected": det,
            "expected": "fonte " + " ou ".join(_fmt(s) for s in exp["sizes_pt"]) + ", espaçamento simples",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Elemento que as Diretrizes pedem em fonte menor e espaço simples está com outro tamanho ou entrelinha."
            + (" Confirme que é mesmo uma citação com mais de três linhas." if ps[0].role == "long_quote" else ""),
            "suggested_action": "Escolher o tamanho (10 ou 11) para os trechos fora desses valores; o espaçamento passa a simples. "
                                "Trechos que já estão em 10 ou 11 não mudam. O texto não muda. O sistema não escolhe o tamanho por você.",
            "fix": None,
            "fix_options": [
                {"id": f"tamanho_{_fmt(size)}",
                 "label": f"Fonte {_fmt(size)} onde estiver fora de 10/11, e espaçamento simples",
                 "fix": {"action": "format_small_text", "params": {"paragraphs": [p.index for p in ps], "size_pt": size, "keep_sizes": exp["sizes_pt"], "line_spacing": exp["line_spacing"]}}}
                for size in exp["sizes_pt"]
            ],
        }
        for det, ps in _group(pairs).items()
    ]


def check_long_quote_indent(rule, model):
    """Recomendação: recuo de 4 cm à esquerda nas citações longas."""
    exp = rule["expected_value"]
    targets = _targets(model, rule)
    if not targets:
        return [{"not_applicable": True}]
    pairs = []
    for p in targets:
        left = _cm(p.props["left_indent_twips"])
        if abs(left - exp["left_indent_cm"]) > exp["tolerance_cm"]:
            pairs.append((p, f"recuo {_fmt(left)} cm"))
    return [
        {
            "detected": det,
            "expected": f"recuo de {_fmt(exp['left_indent_cm'])} cm à esquerda" + (" (recomendação)" if rule.get("normative_force") == "recommended" else ""),
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": f"As Diretrizes preveem recuo de {_fmt(exp['left_indent_cm'])} cm para citações com mais de três linhas." + _force_note(rule),
            "suggested_action": _suggest(rule, f"Aplicar recuo de {_fmt(exp['left_indent_cm'])} cm à esquerda."),
            "fix": {"action": "set_left_indent", "params": {"paragraphs": [p.index for p in ps], "value_cm": exp["left_indent_cm"]}},
        }
        for det, ps in _group(pairs).items()
    ]


_CIT_YEAR = r"(?:19|20)\d{2}[a-z]?"
_CIT_WORD = r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ'’-]*"
_CIT_CAPS_WORD = r"[A-ZÀ-ÖØ-Þ][A-ZÀ-ÖØ-Þ'’-]{1,}"
_CIT_PARTICLES = {"de", "da", "do", "das", "dos", "e"}


def _cit_display_text(p) -> str:
    """Texto como aparece na folha: caixa alta por formatação (w:caps) conta."""
    if p.runs:
        return "".join(r.text.upper() if r.caps else r.text for r in p.runs)
    return p.text


def _cit_suggested(name: str) -> str:
    parts = []
    for i, token in enumerate(name.split()):
        if i and token.lower() in _CIT_PARTICLES:
            parts.append(token.lower())
        else:
            parts.append("-".join(part[:1].upper() + part[1:].lower() for part in token.split("-")))
    return " ".join(parts)


def check_citation_author_case(rule, model):
    """CIT-003: sobrenome do autor em maiúsculas e minúsculas na chamada.

    As Diretrizes UFMG 3. ed. adotam a NBR 10520/2023 para citações
    (seção 2). Nessa edição, a chamada autor-data usa o sobrenome com só
    a inicial maiúscula, também entre parênteses. Antes, entre parênteses,
    o sobrenome ia todo em caixa alta. Na lista de referências o sobrenome
    continua em caixa alta, por isso a região pós-textual fica fora.
    Siglas de instituição podem ficar em caixa alta e são exceções
    declaradas na regra. Sem correção automática: reescrever nome de
    pessoa exige conferência de grafia interna, como Mc e apóstrofo.
    """
    exp = rule.get("expected_value") or {}
    acronyms = {a.upper() for a in exp.get("acronym_exceptions", [])}
    targets = _targets(model, rule)
    pairs = []
    found_citation = False
    for p in targets:
        text = _cit_display_text(p)
        bad: list[str] = []

        def consider(author_part: str) -> None:
            nonlocal found_citation
            tokens = re.findall(_CIT_WORD, author_part)
            meaningful = [t for t in tokens if t.lower() not in ("et", "al", "apud")]
            if meaningful:
                found_citation = True
            caps = [t for t in meaningful
                    if len(t) >= 2 and t == t.upper() and t.upper() not in acronyms
                    and t.lower() not in _CIT_PARTICLES]
            for token in caps:
                if token not in bad:
                    bad.append(token)

        # Chamada entre parênteses: (SILVA, 2020), (SILVA et al., 2020, p. 15),
        # (SILVA apud SANTOS, 2020), várias obras separadas por ponto e vírgula.
        for content in re.findall(r"\(([^()]*)\)", text):
            for segment in content.split(";"):
                m = re.search(rf"\b{_CIT_YEAR}\b", segment)
                if not m:
                    continue
                author_part = segment[:m.start()]
                if re.search(r"[A-Za-zÀ-ÖØ-öø-ÿ]", author_part):
                    consider(author_part)
        # Chamada narrativa: SILVA (2020), SILVA e SANTOS (2020), Silva (2020).
        narrative = re.findall(
            rf"\b((?:{_CIT_WORD}\s+){{0,3}}[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'’-]+(?:\s+et al\.)?)\s*\(\s*{_CIT_YEAR}\b", text)
        for name in narrative:
            if name.split()[-1].lower() in ("figura", "tabela", "quadro", "gráfico", "grafico"):
                continue
            consider(name)
        if bad:
            pairs.append((p, "sobrenome em caixa alta: " + ", ".join(bad)))
    if not found_citation:
        return [{"not_applicable": True}]
    return [
        {
            "detected": det,
            "expected": "sobrenome com só a inicial maiúscula, também entre parênteses, como em (Silva, 2020)",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "Na chamada autor-data o sobrenome vai em maiúsculas e minúsculas, dentro e fora dos parênteses. "
                           "A caixa alta integral era a forma anterior. Na lista de referências, no fim do trabalho, o sobrenome continua em caixa alta. "
                           "Se o nome apontado for sigla de instituição, ele pode ficar em caixa alta e esta ocorrência pode ser ignorada.",
            "suggested_action": "Reescrever o sobrenome com só a inicial maiúscula, conferindo grafia interna de nomes como Mc e apóstrofo. "
                                "Forma sugerida: " + ", ".join(_cit_suggested(t) for t in det.split(": ", 1)[1].split(", ")) + ".",
            "fix": None,
        }
        for det, ps in _group(pairs).items()
    ]


# ------------------------------------------------------------------ paginação
def check_page_field(rule, model):
    """NUM-001, separada por critério (declarados na regra, em `criteria`).

    Normativos, a confirmar na fonte: número visível (exibicao) e posição
    (posicao). Técnico do NORMALIZA: número gerado por campo automático
    (campo_automatico), sinalizado como sugestão e nunca como exigência."""
    exp = rule["expected_value"]
    alignment = exp["alignment"]
    with_field = [h for h in model.headers if h.has_page_field]
    fixed = [h for h in model.headers if h.fixed_number_text and not h.has_page_field]
    in_footer = [f for f in model.footers if f.has_page_field or f.fixed_number_text]
    out = []
    if not with_field and not fixed and in_footer:
        out.append({
            "criterion": "posicao",
            "detected": "número de página no rodapé",
            "expected": "canto superior " + {"right": "direito", "left": "esquerdo"}.get(alignment, alignment),
            "locations": {"headers": [f.part for f in in_footer]},
            "explanation": "O número de página está no rodapé, não na posição prevista.",
            "suggested_action": "Mover o número de página para o cabeçalho, alinhado à direita.",
            "fix": None,
            "severity": "error",
        })
    elif not with_field and not fixed:
        out.append({
            "criterion": "exibicao",
            "detected": "nenhum número de página no cabeçalho" if model.headers else "nenhum cabeçalho",
            "expected": "número de página no cabeçalho",
            "locations": {"headers": [h.part for h in model.headers]} if model.headers else {"document": True},
            "explanation": "Não foi encontrado número de página nos cabeçalhos.",
            "suggested_action": "Inserir o número de página no cabeçalho a partir da Introdução, usando quebras de seção.",
            "fix": None,
            "severity": "error",
        })
    misaligned = [h for h in with_field if h.page_field_alignment != alignment]
    if misaligned:
        out.append({
            "criterion": "posicao",
            "detected": "número alinhado " + ", ".join(sorted({ALIGN_LABEL.get(h.page_field_alignment or "left", h.page_field_alignment or "?") for h in misaligned})),
            "expected": "canto superior " + {"right": "direito", "left": "esquerdo"}.get(alignment, alignment),
            "locations": {"headers": [h.part for h in misaligned]},
            "explanation": "O número de página não está na posição prevista.",
            "suggested_action": "Alinhar o número de página à direita no cabeçalho.",
            "fix": None,
            "severity": "error",
        })
    textual_sections = {p.section_index for p in model.paragraphs if p.region in ("textual", "posttextual")}
    numbered = [h for h in model.headers + model.footers if h.has_page_field]
    non_arabic = sorted({h.page_field_format for h in numbered
                         if h.page_field_format and h.page_field_format.lower() not in ("arabic",)
                         and set(h.section_indexes) & textual_sections}
                        | {s.page_number_format for s in model.sections
                           if s.index in textual_sections and s.page_number_format not in (None, "decimal")})
    if non_arabic and exp.get("format") == "decimal":
        out.append({
            "criterion": "algarismos",
            "detected": "numeração em formato " + ", ".join(non_arabic),
            "expected": "algarismos arábicos",
            "locations": {"sections": sorted(i + 1 for i in textual_sections)},
            "explanation": "Nas seções da parte textual ou pós-textual, o número de página não está em algarismos arábicos.",
            "suggested_action": "No Word, em Formatar números de página, escolher 1, 2, 3 para essas seções.",
            "fix": None,
            "severity": "error",
        })
    if fixed:
        out.append({
            "criterion": "campo_automatico",
            "detected": "número de página digitado como texto",
            "expected": "número gerado por campo automático (critério técnico)",
            "locations": {"headers": [h.part for h in fixed]},
            "explanation": "Critério técnico do NORMALIZA, não exigência da fonte: número digitado não acompanha a paginação "
                           "real quando o texto muda. Não há evidência conferida de que a fonte exija campo automático.",
            "suggested_action": "Se quiser, substituir o número digitado por um campo automático de página.",
            "fix": None,
            "severity": "suggestion",
        })
    # Só pede conferência manual da página inicial quando há número no
    # cabeçalho. Sem número, ou só no rodapé, já existe ocorrência concreta;
    # somar a não verificável duplicava o aviso em todo diagnóstico.
    if with_field:
        out.append({
        "criterion": "exibicao",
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


def check_page_number_size(rule, model):
    """NUM-002: tamanho do número de página gerado pelo campo PAGE (cabeçalho ou rodapé).

    Só diagnostica: corrigir exigiria alterar o cabeçalho, fora das partes que a
    conferência de integridade autoriza nesta versão."""
    exp = rule["expected_value"]
    numbered = [h for h in model.headers + model.footers if h.has_page_field]
    if not numbered:
        return [{"not_applicable": True}]
    bad = [h for h in numbered if any(s not in exp["sizes_pt"] for s in h.page_field_sizes)]
    if not bad:
        return []
    sizes = sorted({s for h in bad for s in h.page_field_sizes})
    allowed = " ou ".join(_fmt(s) for s in exp["sizes_pt"])
    return [{
        "detected": "número de página em " + ", ".join(f"{_fmt(s)} pt" for s in sizes),
        "expected": f"fonte {allowed}",
        "locations": {"headers": [h.part for h in bad]},
        "explanation": f"O número de página não está em fonte {allowed}, como as Diretrizes preveem para a paginação.",
        "suggested_action": f"No cabeçalho, selecionar o número de página e aplicar tamanho {allowed}.",
        "fix": None,
    }]


def _toc_entry_title(text: str) -> str:
    """Título de uma entrada de sumário, sem pontilhado nem número de página."""
    return re.sub(r"[\s.·…_\-–]*\d+\s*$", "", text).strip()


def _same_title(a: str, b: str) -> bool:
    return re.sub(r"\s+", " ", a).strip().casefold() == re.sub(r"\s+", " ", b).strip().casefold()


def check_toc(rule, model):
    """SUM-001: correspondência do sumário com os títulos (seção 3.2.10).

    A comparação automática é o meio técnico de verificar sequência e grafia,
    ignorando maiúsculas/minúsculas porque a caixa alta pode ser só formatação.
    campo_toc continua critério técnico, sem evidência de exigência na fonte."""
    exp = rule["expected_value"]
    levels = set(exp["heading_levels"])
    entries = [p for p in model.paragraphs if p.role == "toc" and _toc_entry_title(p.text)]
    has_field = bool(model.inventory.get("has_toc_field"))
    if not entries and not has_field:
        return [{
            "criterion": "comparacao_entradas",
            "detected": "sumário não identificado",
            "expected": "sumário com as seções do trabalho",
            "locations": {"document": True},
            "explanation": "O analisador não encontrou sumário (nem campo automático nem estilo de sumário). "
                           "A correspondência entre sumário e títulos não pôde ser verificada.",
            "suggested_action": "Se o trabalho tem sumário, conferir manualmente se as entradas seguem os títulos do texto.",
            "fix": None,
            "unverifiable": True,
        }]
    out = []
    if entries and not has_field:
        out.append({
            "criterion": "campo_toc",
            "detected": "sumário digitado, sem campo automático",
            "expected": "sumário gerado por campo automático (critério técnico)",
            "locations": {"paragraphs": [_ploc(p) for p in entries]},
            "explanation": "Critério técnico do NORMALIZA, não exigência da fonte: um sumário digitado não se atualiza quando "
                           "títulos ou páginas mudam.",
            "suggested_action": "Se quiser, gerar o sumário pelo Word (Referências > Sumário) a partir dos estilos de título.",
            "fix": None,
            "severity": "suggestion",
        })
    headings = [p for p in model.paragraphs if p.role in ("heading", "heading_like") and p.heading_level in levels
                and p.region in ("textual", "posttextual")]
    titles = [_toc_entry_title(p.text) for p in entries]
    orphan = [p for p, title in zip(entries, titles) if not any(_same_title(title, h.text) for h in headings)]
    missing = [h for h in headings if not any(_same_title(title, h.text) for title in titles)]
    if entries and orphan:
        out.append({
            "criterion": "comparacao_entradas",
            "detected": f"{len(orphan)} entrada(s) do sumário sem título igual no texto",
            "expected": "entradas com a mesma sequência e grafia dos títulos",
            "locations": {"paragraphs": [_ploc(p) for p in orphan]},
            "explanation": "A entrada não coincide com nenhum título do texto (desconsiderando maiúsculas), e a fonte pede a mesma sequência e grafia dos títulos. "
                           "Pode ser sumário desatualizado ou título reescrito.",
            "suggested_action": "Conferir a grafia do título no texto e no sumário; se o sumário é automático, atualizá-lo.",
            "fix": None,
            "severity": "suggestion",
        })
    if entries and missing:
        out.append({
            "criterion": "comparacao_entradas",
            "detected": f"{len(missing)} título(s) do texto sem entrada no sumário",
            "expected": "títulos de nível " + ", ".join(map(str, sorted(levels))) + " presentes no sumário",
            "locations": {"paragraphs": [_ploc(p) for p in missing]},
            "explanation": "O título aparece no texto, mas não no sumário, que deve apresentar as seções e subseções do trabalho.",
            "suggested_action": "Atualizar o sumário ou conferir se o título usa estilo de título.",
            "fix": None,
            "severity": "suggestion",
        })
    if entries:
        matched = []
        for title in titles:
            idx = next((i for i, h in enumerate(headings) if _same_title(title, h.text)), None)
            if idx is not None:
                matched.append(idx)
        if matched != sorted(matched):
            out.append({
                "criterion": "comparacao_entradas",
                "detected": "entradas do sumário fora da sequência dos títulos no texto",
                "expected": "entradas na mesma sequência dos títulos",
                "locations": {"paragraphs": [_ploc(p) for p in entries]},
                "explanation": "A ordem das entradas que têm título correspondente difere da ordem dos títulos no texto.",
                "suggested_action": "Atualizar o sumário ou conferir a ordem das entradas digitadas.",
                "fix": None,
                "severity": "suggestion",
            })
        sem_numero = [p for p in entries if not re.search(r"\d+\s*$", p.text.strip())]
        if sem_numero:
            out.append({
                "criterion": "comparacao_entradas",
                "detected": f"{len(sem_numero)} entrada(s) do sumário sem número de folha",
                "expected": "cada entrada seguida do número da folha ou página",
                "locations": {"paragraphs": [_ploc(p) for p in sem_numero]},
                "explanation": "A fonte pede o número da folha ou página depois de cada título no sumário.",
                "suggested_action": "Atualizar o sumário automático ou completar o número das entradas digitadas.",
                "fix": None,
                "severity": "suggestion",
            })
    return out


# ----------------------------------------------------------------- estrutura
def check_landmarks(rule, model):
    lm = model.landmarks
    missing = [n for n, k in (("INTRODUÇÃO", "introducao"), ("REFERÊNCIAS", "referencias")) if lm.get(k) is None]
    if not missing:
        return []
    return [{
        "criterion": "marcadores",
        "detected": "marcador não encontrado: " + ", ".join(missing),
        "expected": "títulos INTRODUÇÃO e REFERÊNCIAS identificáveis, com estilo de título ou em negrito e caixa alta (critério técnico)",
        "locations": {"document": True},
        "explanation": "Critério técnico do NORMALIZA, não exigência da fonte: sem esses marcadores, o sistema não delimita com segurança "
                       "a parte textual, e as regras do texto ficam com confiança baixa. Não encontrar os marcadores não prova que "
                       "os elementos faltam no trabalho.",
        "suggested_action": "Se a introdução e as referências existem, aplicar a elas o estilo \"Título 1\" e analisar de novo.",
        "fix": None,
        "severity": "suggestion",
    }]


def check_catalog_card(rule, model):
    return [{
        "detected": "requisito dependente do curso",
        "expected": "consultar a regra do curso",
        "locations": {"document": True},
        "explanation": "Nas Diretrizes UFMG conferidas (capítulo 3 e seção 3.2.2), a ficha catalográfica é obrigatória para teses e "
                       "dissertações e, nas monografias, segue as normas vigentes nos cursos. Sem a regra do curso, o sistema não "
                       "aponta ausência como erro.",
        "suggested_action": "Confirmar com o colegiado ou a biblioteca da sua unidade se o TCC precisa de ficha catalográfica.",
        "fix": None,
        "unverifiable": True,
    }]


def check_abstract(rule, model):
    """RES-001: resumo em língua vernácula, extensão e palavras-chave.

    Diretrizes UFMG 3. ed., seção 3.2.8: resumo obrigatório, de 150 a 500
    palavras, com palavras-chave abaixo, iniciais minúsculas salvo nomes
    próprios e científicos, separadas por ponto e vírgula e fechadas por
    ponto. A faixa e o formato conferem com os guias de biblioteca sobre a
    NBR 6028:2021, que as Diretrizes mandam consultar para mais detalhes.
    Só o resumo em português é avaliado: o título RESUMO identifica o bloco,
    que termina no próximo título ou nas palavras-chave. Resumo em outro
    idioma, com título ABSTRACT ou equivalente, fica fora porque a contagem
    e a expressão das palavras-chave mudam de língua. Sem correção
    automática: encurtar ou alongar resumo é escrita da autora.
    """
    exp = rule["expected_value"]
    paras = model.paragraphs
    start = next((i for i, p in enumerate(paras)
                  if p.role in ("heading", "heading_like")
                  and re.sub(r"[^A-ZÀ-Þ]", "", p.text.upper()) == "RESUMO"), None)
    if start is None:
        return [{
            "detected": "resumo não identificado",
            "expected": "elemento RESUMO antes da parte textual",
            "locations": {"document": True},
            "explanation": "O analisador não encontrou título RESUMO. O resumo é elemento obrigatório, mas não "
                           "encontrar o título não prova que ele falta, pode estar sem estilo de título.",
            "suggested_action": "Se o resumo existe, aplicar o estilo de título ao título RESUMO e analisar de novo. "
                                "Se não existe, incluí-lo antes do sumário.",
            "fix": None,
            "unverifiable": True,
        }]
    body, keywords = [], None
    for p in paras[start + 1:]:
        if p.role in ("heading", "heading_like") and p.text.strip():
            break
        text = p.text.strip()
        if not text:
            continue
        if re.match(r"(?i)palavras[-\s]?chave\b", text):
            keywords = p
            break
        body.append(p)
    out = []
    words = sum(len(re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[-'][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*", p.text)) for p in body)
    lo, hi = exp["min_words"], exp["max_words"]
    if body and not lo <= words <= hi:
        out.append({
            "detected": f"resumo com {words} palavras",
            "expected": f"resumo de {lo} a {hi} palavras",
            "locations": {"paragraphs": [_ploc(p) for p in body]},
            "explanation": "A extensão do resumo em língua vernácula está fora da faixa prevista nas Diretrizes. "
                           "A contagem soma os parágrafos entre o título RESUMO e as palavras-chave.",
            "suggested_action": "Reescrever o resumo para ficar entre "
                                f"{lo} e {hi} palavras, mantendo objeto, objetivos, metodologia, resultados e conclusão.",
            "fix": None,
        })
    if keywords is None:
        out.append({
            "detected": "palavras-chave não encontradas abaixo do resumo",
            "expected": "linha Palavras-chave logo abaixo do resumo",
            "locations": {"paragraphs": [_ploc(paras[start])]},
            "explanation": "As palavras-chave ficam abaixo do resumo, precedidas da expressão Palavras-chave. "
                           "Elas podem estar em caixa de texto, que o analisador não lê como parágrafo.",
            "suggested_action": "Incluir as palavras-chave logo abaixo do resumo, separadas por ponto e vírgula "
                                "e fechadas por ponto final.",
            "fix": None,
        })
    else:
        text = keywords.text.strip()
        rest = re.sub(r"(?i)^palavras[-\s]?chave\s*:?\s*", "", text)
        issues = []
        if ":" not in text.split(";")[0]:
            issues.append("sem dois-pontos depois de Palavras-chave")
        if ";" not in rest and "," in rest:
            issues.append("separadas por vírgula, não por ponto e vírgula")
        if not rest.rstrip().endswith("."):
            issues.append("sem ponto final")
        if issues:
            out.append({
                "detected": "palavras-chave " + "; ".join(issues),
                "expected": "Palavras-chave: termo; termo; termo.",
                "locations": {"paragraphs": [_ploc(keywords)]},
                "explanation": "O formato das palavras-chave difere do previsto: expressão Palavras-chave, termos "
                               "separados por ponto e vírgula e ponto final. Iniciais minúsculas não são apontadas, "
                               "porque nomes próprios e científicos levam maiúscula.",
                "suggested_action": "Ajustar a linha para o formato Palavras-chave: termo; termo; termo.",
                "fix": None,
            })
    return out


# --------------------------------------------------------------- referências
def _ref_key(text: str) -> str:
    """Primeira palavra da referência, sem acento, para comparar ordem alfabética."""
    first = re.split(r"[,.;:\s]", text.strip(), maxsplit=1)[0]
    plain = unicodedata.normalize("NFKD", first)
    return "".join(c for c in plain if not unicodedata.combining(c)).casefold()


def check_references_layout(rule, model):
    targets = _targets(model, rule)
    if not targets:
        return [{"not_applicable": True}]
    out = []
    keys = [_ref_key(p.text) for p in targets]
    fora = [targets[i] for i in range(1, len(keys)) if keys[i] and keys[i - 1] and keys[i] < keys[i - 1]]
    if fora:
        out.append({
            "detected": "referências fora de ordem alfabética",
            "expected": "ordem alfabética (recomendação)",
            "locations": {"paragraphs": [_ploc(p) for p in fora]},
            "explanation": "A lista não segue a ordem alfabética recomendada nas Diretrizes. A comparação usa a primeira "
                           "palavra de cada referência, então confira entradas que começam por título ou autor repetido.",
            "suggested_action": "Se quiser seguir a recomendação, reordenar a lista manualmente. O sistema não reordena referências.",
            "fix": None,
        })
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
    out += [
        {
            "detected": det,
            "expected": "alinhadas à esquerda, espaçamento simples (recomendação)",
            "locations": {"paragraphs": [_ploc(p) for p in ps]},
            "explanation": "A apresentação da lista de referências difere da recomendação das Diretrizes." + _force_note(rule),
            "suggested_action": _suggest(rule, "Alinhar à esquerda e aplicar espaçamento simples (o texto das referências não é alterado)."),
            "fix": {"action": "format_reference", "params": {"paragraphs": [p.index for p in ps]}},
        }
        for det, ps in _group(pairs).items()
    ]
    return out


CHECKS: dict[str, Callable] = {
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
    "long_quote.small_text": check_small_text,
    "small_text.captions": check_small_text,
    "long_quote.indent": check_long_quote_indent,
    "citation.author_case": check_citation_author_case,
    "pagination.page_field": check_page_field,
    "pagination.number_size": check_page_number_size,
    "toc.consistency": check_toc,
    "structure.landmarks": check_landmarks,
    "structure.catalog_card_notice": check_catalog_card,
    "references.layout": check_references_layout,
    "abstract.format": check_abstract,
}
