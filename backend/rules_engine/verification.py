"""Critério único para uma regra poder executar.

Usado pelo carregador (ao ler os arquivos) e pelo motor (ao diagnosticar,
inclusive com perfis montados em memória). Nenhum dos dois testa esses campos
por conta própria: mudar o critério aqui muda os dois lugares.

Também exige origem determinada e coerente (camada normativa e
correspondência com a ABNT só com evidência). Além do registro de conferência,
a regra só executa se a verificação que ela
declara (`check`) existir no motor: regra cadastrada e carregada não é regra
executada.

Proteção contra regressão: tests/rules_engine/test_verification_contract.py
guarda uma cópia independente da lista de exigências. Remover ou renomear um
item aqui quebra esse teste, então a mudança só passa se for intencional e
revisada.
"""
from __future__ import annotations

import re

from .checks import CHECKS

EXECUTABLE_STATUSES = {"human_verified", "auxiliary_check"}


def _get(rule: dict, path: str):
    obj = rule
    for key in path.split("."):
        if not isinstance(obj, dict):
            return None
        obj = obj.get(key)
    return obj


def _present(value) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    return value not in (None, "", [], {})


def _is_true(value) -> bool:
    return value is True


# ------------------------------------------------------------------ páginas
# Página impressa (a que aparece na folha) e página do PDF (posição no arquivo)
# ficam em campos separados e nunca são confundidas nem estimadas.
PAGE_STATUSES = {
    "recorded",        # número registrado (value obrigatório)
    "not_applicable",  # a fonte não tem esse tipo de paginação (note obrigatória)
    "unavailable",     # procurado e não obtido (note obrigatória)
    "pending",         # ainda não determinado
}
PAGE_RESOLVED = {"recorded", "not_applicable", "unavailable"}
LEGACY_SOURCE_FIELDS = ("page", "location", "norm")
_PAGE_NUMBER_IN_TEXT = re.compile(r"\b(p\.|pp\.|pág\.?|página|pagina)\s*\d", re.IGNORECASE)


def _valid_page_value(value) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value > 0
    return isinstance(value, str) and bool(re.fullmatch(r"\d+|[ivxlcdm]+", value.strip(), re.IGNORECASE))


def page_problems(page, label: str) -> list[str]:
    """Estrutura de uma página ({status, value, note})."""
    if not isinstance(page, dict):
        return [f"{label} ausente (use {{status, value, note}})"]
    status = page.get("status")
    if status not in PAGE_STATUSES:
        return [f"{label}.status inválido ({status})"]
    value, note = page.get("value"), page.get("note")
    if status == "recorded" and not _valid_page_value(value):
        return [f"{label} registrada sem número válido"]
    if status != "recorded" and value is not None:
        return [f"{label} com número mas status {status}: número só com status recorded (nunca estimado)"]
    if status in ("not_applicable", "unavailable") and not _present(note):
        return [f"{label} {status} exige justificativa (note)"]
    return []


def location_problems(src: dict, prefix: str = "source") -> list[str]:
    """Estrutura da localização: campos antigos recusados, páginas bem formadas,
    descrição livre sem número de página."""
    if not isinstance(src, dict):
        return [f"{prefix} ausente"]
    problems = []
    for legacy in LEGACY_SOURCE_FIELDS:
        if legacy in src and prefix == "source":
            problems.append(f"{prefix}.{legacy} não é aceito: use section, page_printed, page_pdf e locator"
                            + (" (a correspondência com a ABNT fica em abnt_basis, com evidência)" if legacy == "norm" else ""))
    for key in ("page_printed", "page_pdf"):
        problems += page_problems(src.get(key), f"{prefix}.{key}")
    if isinstance(src.get("locator"), str) and _PAGE_NUMBER_IN_TEXT.search(src["locator"]):
        problems.append(f"{prefix}.locator não pode trazer número de página (use page_printed ou page_pdf)")
    return problems


def _page_resolved(page) -> bool:
    return isinstance(page, dict) and page.get("status") in PAGE_RESOLVED and not page_problems(page, "p")


def _location_sufficient(src) -> bool:
    """Seção e ao menos uma página registrada; ou, se as duas páginas não se
    aplicam à fonte, seção e descrição do local."""
    if not isinstance(src, dict) or not _present(src.get("section")):
        return False
    pages = [src.get("page_printed") or {}, src.get("page_pdf") or {}]
    if any(p.get("status") == "recorded" for p in pages):
        return True
    return all(p.get("status") == "not_applicable" for p in pages) and _present(src.get("locator"))


def _some_location(src) -> bool:
    if not isinstance(src, dict):
        return False
    pages = [src.get("page_printed") or {}, src.get("page_pdf") or {}]
    return (_present(src.get("section")) or _present(src.get("locator"))
            or any(p.get("value") is not None or _present(p.get("note")) for p in pages))


# Registro completo de conferência humana exigido para executar: (campo, rótulo, teste).
HUMAN_RECORD: list[tuple[str, str, callable]] = [
    ("source.document", "publicação, com título completo (source.document)", _present),
    ("source.edition", "edição (source.edition)", _present),
    ("source.year", "ano (source.year)", _present),
    ("source.section", "seção ou subseção (source.section)", _present),
    ("source.page_printed", "página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed)", _page_resolved),
    ("source.page_pdf", "página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf)", _page_resolved),
    ("source", "localização suficiente para conferência: seção e ao menos uma página registrada (source)", _location_sufficient),
    ("source.excerpt", "trecho literal da fonte (source.excerpt)", _present),
    ("source.excerpt_verified", "conferência literal do trecho (source.excerpt_verified)", _is_true),
    ("normative_force_confirmed", "classificação normativa confirmada (normative_force_confirmed)", _is_true),
    ("validation.verified_by", "quem conferiu (validation.verified_by)", _present),
    ("validation.last_verified_at", "data da conferência (validation.last_verified_at)", _present),
    ("validation.method", "método da conferência (validation.method)", _present),
]

# Mínimo exigido de qualquer regra marcada human_verified, mesmo desligada
# (subconjunto de HUMAN_RECORD; o resto pode faltar enquanto ela não roda).
HUMAN_VERIFIED_MINIMUM = ("source.section", "validation.last_verified_at", "validation.method")
# Mínimo de uma regra com fonte apenas localizada: algum local registrado.
SOURCE_LOCATED_LABEL = "algum local da fonte (source.section, source.locator ou uma página com número ou nota)"


def _gaps(rule: dict, paths) -> list[str]:
    return [label for path, label, ok in HUMAN_RECORD if path in paths and not ok(_get(rule, path))]


# ---------------------------------------------------------------- camadas
# De onde vem a exigência (eixo separado da força normativa, que diz se ela é
# obrigatória, recomendada, condicional ou informativa).
NORMATIVE_LAYERS = {
    "abnt_requirement",      # exigência expressa em norma ABNT, com trecho conferido
    "ufmg_guideline",        # orientação ou adaptação institucional das Diretrizes UFMG
    "course_unit_specific",  # instrução do curso, da unidade ou do orientador
    "normaliza_technical",   # verificação técnica do NORMALIZA, sem força normativa
    "undetermined",          # origem ainda não determinada (pesquisa documental pendente)
}
# Correspondência com norma ABNT. Só "verified" permite citar a norma.
ABNT_BASIS_STATUSES = {"not_established", "verified", "not_applicable"}
# Evidência exigida para afirmar que uma regra corresponde a uma norma ABNT:
# (campo, rótulo, teste). Sem tudo isso, a correspondência fica "not_established".
ABNT_VERIFIED_RECORD: list[tuple[str, str, callable]] = [
    ("norm", "identificação da norma (abnt_basis.norm)", _present),
    ("edition", "edição da norma (abnt_basis.edition)", _present),
    ("section", "seção ou subseção da norma (abnt_basis.section)", _present),
    ("page_printed", "página impressa determinada, quando houver (abnt_basis.page_printed)", _page_resolved),
    ("page_pdf", "página do PDF registrada (abnt_basis.page_pdf)", lambda p: isinstance(p, dict) and p.get("status") == "recorded" and not page_problems(p, "p")),
    ("excerpt", "trecho literal da norma (abnt_basis.excerpt)", _present),
    ("excerpt_verified", "confirmação humana do trecho (abnt_basis.excerpt_verified)", _is_true),
    ("verified_by", "quem conferiu (abnt_basis.verified_by)", _present),
    ("verified_at", "data da conferência (abnt_basis.verified_at)", _present),
]
ABNT_EVIDENCE_FIELDS = ("norm", "edition", "section", "excerpt", "verified_by", "verified_at")


def abnt_basis_problems(rule: dict) -> list[str]:
    """Nenhuma norma ABNT é associada a uma regra sem evidência conferida."""
    basis = rule.get("abnt_basis")
    if not isinstance(basis, dict):
        return ["abnt_basis ausente"]
    if "location" in basis:
        return ["abnt_basis.location não é aceito: use section, page_printed e page_pdf"]
    status = basis.get("status")
    if status not in ABNT_BASIS_STATUSES:
        return [f"abnt_basis.status inválido ({status})"]
    problems = []
    for key in ("page_printed", "page_pdf"):
        problems += page_problems(basis.get(key), f"abnt_basis.{key}")
    if status == "verified":
        missing = [label for key, label, ok in ABNT_VERIFIED_RECORD if not ok(basis.get(key))]
        if missing:
            problems.append("correspondência ABNT marcada como conferida sem: " + "; ".join(missing))
    else:
        filled = [k for k in ABNT_EVIDENCE_FIELDS if _present(basis.get(k))]
        if "norm" in filled:
            problems.append(f"norma ABNT associada sem evidência conferida (abnt_basis.status = {status})")
        elif filled or basis.get("excerpt_verified"):
            problems.append(f"evidência ABNT parcial com status {status}: complete e marque verified, ou deixe vazio")
    return problems


def layer_problems(rule: dict) -> list[str]:
    """Coerência entre camada, instituição da fonte, status e correspondência ABNT."""
    layer = rule.get("normative_layer")
    if layer not in NORMATIVE_LAYERS:
        return [f"normative_layer inválida ({layer})"]
    institution = _get(rule, "source.institution")
    basis_status = _get(rule, "abnt_basis.status")
    status = _get(rule, "validation.status")
    problems = []
    if layer == "abnt_requirement" and (institution != "ABNT" or basis_status != "verified"):
        problems.append("exigência ABNT exige fonte ABNT e correspondência conferida (abnt_basis.status = verified)")
    if layer == "ufmg_guideline" and institution != "UFMG":
        problems.append("orientação UFMG exige fonte UFMG")
    if layer == "course_unit_specific" and institution in (None, "ABNT", "UFMG", "NORMALIZA"):
        problems.append("instrução de curso/unidade exige a fonte do curso ou da unidade")
    if (layer == "normaliza_technical") != (status == "auxiliary_check"):
        problems.append("só verificação técnica do NORMALIZA usa auxiliary_check, e vice-versa")
    if layer == "normaliza_technical" and (institution != "NORMALIZA" or basis_status != "not_applicable"):
        problems.append("verificação técnica do NORMALIZA não tem fonte nem correspondência normativa")
    if layer == "undetermined" and status != "pending_source_verification":
        problems.append("origem não determinada só é admitida em regra pendente de verificação da fonte")
    return problems


def auxiliary_check_problem(rule: dict) -> str | None:
    """auxiliary_check só vale para verificação técnica do próprio NORMALIZA, sem norma."""
    if (_get(rule, "source.institution") != "NORMALIZA" or _get(rule, "source.norm")
            or rule.get("normative_layer") != "normaliza_technical"
            or _get(rule, "abnt_basis.status") != "not_applicable"):
        return "auxiliary_check com fonte normativa (só vale para verificação técnica do NORMALIZA, sem norma)"
    return None


# ------------------------------------------------- critérios dentro de uma regra
# Uma regra pode declarar critérios separados: o que a fonte exige (normative)
# e o que é só técnica do NORMALIZA (technical), sem força normativa.
CRITERION_KINDS = {"normative", "technical"}


def criteria_problems(rule: dict) -> list[str]:
    criteria = rule.get("criteria")
    if criteria is None:
        return []
    if not isinstance(criteria, list) or not criteria:
        return ["criteria precisa ser uma lista não vazia"]
    problems, seen = [], set()
    for c in criteria:
        if not isinstance(c, dict):
            problems.append("critério malformado")
            continue
        cid = c.get("id")
        if not _present(cid) or cid in seen:
            problems.append(f"critério sem id ou com id repetido ({cid})")
        seen.add(cid)
        if c.get("kind") not in CRITERION_KINDS:
            problems.append(f"critério {cid}: kind inválido ({c.get('kind')})")
        if not _present(c.get("description")) or not _present(c.get("basis")):
            problems.append(f"critério {cid}: descrição e base são obrigatórias")
        if not isinstance(c.get("implemented"), bool):
            problems.append(f"critério {cid}: implemented precisa ser true ou false")
        if c.get("kind") == "technical" and "técnico" not in str(c.get("basis", "")).lower():
            problems.append(f"critério {cid}: critério técnico precisa dizer na base que é técnico, não exigência da fonte")
    return problems


def open_questions_problems(rule: dict) -> list[str]:
    """Pendências documentais da regra (lista de textos), mostradas nas fichas."""
    problems = []
    for key in ("open_questions", "false_positive_risks"):
        q = rule.get(key)
        if q is not None and (not isinstance(q, list) or not all(isinstance(x, str) and x.strip() for x in q)):
            problems.append(f"{key} precisa ser uma lista de textos")
    scope = rule.get("correction_scope")
    if scope is not None and not (isinstance(scope, str) and scope.strip()):
        problems.append("correction_scope precisa ser um texto")
    return problems


def provenance_gaps(rule: dict) -> list[str]:
    """Para executar, a origem da exigência precisa estar determinada e coerente
    e a localização da fonte bem formada."""
    problems = layer_problems(rule) + abnt_basis_problems(rule) + location_problems(rule.get("source"))
    if rule.get("normative_layer") == "undetermined":
        problems.append("camada normativa determinada (normative_layer = undetermined)")
    return problems


def implementation_gap(rule: dict) -> str | None:
    """A verificação declarada em `check` precisa existir no motor (CHECKS).

    Sem ela a regra pode ser cadastrada e carregada, mas nunca executada:
    o carregador recusa `enabled: true` e o motor a trata como bloqueada."""
    check = rule.get("check")
    if check not in CHECKS:
        return f"verificação implementada no motor (a verificação '{check}' não existe)"
    return None


def is_implemented(rule: dict) -> bool:
    return implementation_gap(rule) is None


def status_record_gaps(rule: dict) -> list[str]:
    """Coerência mínima do registro conforme o status, independente de `enabled`."""
    status = _get(rule, "validation.status")
    if status == "human_verified":
        return _gaps(rule, HUMAN_VERIFIED_MINIMUM)
    if status == "source_located":
        return [] if _some_location(rule.get("source")) else [SOURCE_LOCATED_LABEL]
    if status == "auxiliary_check":
        problem = auxiliary_check_problem(rule)
        return [problem] if problem else []
    return []


def execution_gaps(rule: dict) -> list[str]:
    """O que impede a regra de executar. Lista vazia = pode executar.

    Não olha `enabled`: quem chama decide (o carregador recusa `enabled: true`
    com lacunas; o motor não executa regra desligada nem com lacunas)."""
    status = _get(rule, "validation.status")
    gaps: list[str]
    if status == "auxiliary_check":
        problem = auxiliary_check_problem(rule)
        gaps = [problem] if problem else []
    elif status != "human_verified":
        gaps = [f"conferência humana (status atual: {status})"]
    else:
        gaps = _gaps(rule, {path for path, _, _ in HUMAN_RECORD})
    for problem in provenance_gaps(rule):
        if problem not in gaps:
            gaps.append(problem)
    missing_impl = implementation_gap(rule)
    if missing_impl:
        gaps.append(missing_impl)
    return gaps


def can_execute(rule: dict) -> bool:
    return bool(rule.get("enabled")) and not execution_gaps(rule)
