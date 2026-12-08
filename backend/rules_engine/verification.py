"""Critério único para uma regra poder executar.

Usado pelo carregador (ao ler os arquivos) e pelo motor (ao diagnosticar,
inclusive com perfis montados em memória). Nenhum dos dois testa esses campos
por conta própria: mudar o critério aqui muda os dois lugares.

Além do registro de conferência, a regra só executa se a verificação que ela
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


def auxiliary_check_problem(rule: dict) -> str | None:
    """auxiliary_check só vale para verificação técnica do próprio NORMALIZA, sem norma."""
    if _get(rule, "source.institution") != "NORMALIZA" or _get(rule, "source.norm"):
        return "auxiliary_check com fonte normativa (só vale para verificação técnica do NORMALIZA, sem norma)"
    return None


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
    missing_impl = implementation_gap(rule)
    if missing_impl:
        gaps.append(missing_impl)
    return gaps


def can_execute(rule: dict) -> bool:
    return bool(rule.get("enabled")) and not execution_gaps(rule)
