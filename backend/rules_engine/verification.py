"""Critério único para uma regra poder executar.

Usado pelo carregador (ao ler os arquivos) e pelo motor (ao diagnosticar,
inclusive com perfis montados em memória). Mudar o critério aqui muda os dois
lugares; não há segunda cópia da lógica.
"""
from __future__ import annotations

EXECUTABLE_STATUSES = {"human_verified", "auxiliary_check"}

# Campos do registro de conferência humana: (rótulo legível, como obter o valor, teste de presença).
_present = lambda v: bool(v.strip()) if isinstance(v, str) else v not in (None, "", [], {})  # noqa: E731
HUMAN_RECORD = [
    ("trecho literal da fonte (source.excerpt)", lambda r: r["source"].get("excerpt"), _present),
    ("conferência literal do trecho (source.excerpt_verified)", lambda r: r["source"].get("excerpt_verified"), lambda v: v is True),
    ("página (source.page)", lambda r: r["source"].get("page"), _present),
    ("seção (source.section)", lambda r: r["source"].get("section"), _present),
    ("localização da fonte (source.location)", lambda r: r["source"].get("location"), _present),
    ("classificação normativa confirmada (normative_force_confirmed)", lambda r: r.get("normative_force_confirmed"), lambda v: v is True),
    ("quem conferiu (validation.verified_by)", lambda r: r["validation"].get("verified_by"), _present),
    ("data da conferência (validation.last_verified_at)", lambda r: r["validation"].get("last_verified_at"), _present),
    ("método da conferência (validation.method)", lambda r: r["validation"].get("method"), _present),
]


def auxiliary_check_problem(rule: dict) -> str | None:
    """auxiliary_check só vale para verificação técnica do próprio NORMALIZA, sem norma."""
    src = rule.get("source") or {}
    if src.get("institution") != "NORMALIZA" or src.get("norm"):
        return "auxiliary_check com fonte normativa (só vale para verificação técnica do NORMALIZA, sem norma)"
    return None


def execution_gaps(rule: dict) -> list[str]:
    """O que impede a regra de executar. Lista vazia = pode executar.

    Não olha `enabled`: quem chama decide (o carregador recusa `enabled: true`
    com lacunas; o motor não executa regra desligada nem com lacunas)."""
    rule = {**rule, "source": rule.get("source") or {}, "validation": rule.get("validation") or {}}
    status = rule["validation"].get("status")
    if status == "auxiliary_check":
        problem = auxiliary_check_problem(rule)
        return [problem] if problem else []
    if status != "human_verified":
        return [f"conferência humana (status atual: {status})"]
    return [label for label, get, ok in HUMAN_RECORD if not ok(get(rule))]


def can_execute(rule: dict) -> bool:
    return bool(rule.get("enabled")) and not execution_gaps(rule)
