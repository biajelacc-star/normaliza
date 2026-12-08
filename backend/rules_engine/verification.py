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


# Registro completo de conferência humana exigido para executar: (campo, rótulo, teste).
HUMAN_RECORD: list[tuple[str, str, callable]] = [
    ("source.excerpt", "trecho literal da fonte (source.excerpt)", _present),
    ("source.excerpt_verified", "conferência literal do trecho (source.excerpt_verified)", _is_true),
    ("source.page", "página (source.page)", _present),
    ("source.section", "seção (source.section)", _present),
    ("source.location", "localização da fonte (source.location)", _present),
    ("normative_force_confirmed", "classificação normativa confirmada (normative_force_confirmed)", _is_true),
    ("validation.verified_by", "quem conferiu (validation.verified_by)", _present),
    ("validation.last_verified_at", "data da conferência (validation.last_verified_at)", _present),
    ("validation.method", "método da conferência (validation.method)", _present),
]

# Mínimo exigido de qualquer regra marcada human_verified, mesmo desligada
# (subconjunto de HUMAN_RECORD; o resto pode faltar enquanto ela não roda).
HUMAN_VERIFIED_MINIMUM = ("source.location", "validation.last_verified_at", "validation.method")
# Mínimo de uma regra com fonte apenas localizada.
SOURCE_LOCATED_MINIMUM = ("source.location",)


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
ABNT_VERIFIED_RECORD = ("norm", "location", "excerpt")


def abnt_basis_problems(rule: dict) -> list[str]:
    """Nenhuma norma ABNT é associada a uma regra sem evidência conferida."""
    problems = []
    if isinstance(rule.get("source"), dict) and "norm" in rule["source"]:
        problems.append("source.norm não é aceito: a correspondência com a ABNT fica em abnt_basis, com evidência")
    basis = rule.get("abnt_basis")
    if not isinstance(basis, dict):
        return problems + ["abnt_basis ausente"]
    status = basis.get("status")
    if status not in ABNT_BASIS_STATUSES:
        return problems + [f"abnt_basis.status inválido ({status})"]
    if status == "verified":
        missing = [k for k in ABNT_VERIFIED_RECORD if not _present(basis.get(k))]
        if basis.get("excerpt_verified") is not True:
            missing.append("excerpt_verified")
        if missing:
            problems.append("correspondência ABNT marcada como conferida sem: " + ", ".join(f"abnt_basis.{k}" for k in missing))
    elif _present(basis.get("norm")):
        problems.append(f"norma ABNT associada sem evidência conferida (abnt_basis.status = {status})")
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


def provenance_gaps(rule: dict) -> list[str]:
    """Para executar, a origem da exigência precisa estar determinada e coerente."""
    problems = layer_problems(rule) + abnt_basis_problems(rule)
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
        return _gaps(rule, SOURCE_LOCATED_MINIMUM)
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
