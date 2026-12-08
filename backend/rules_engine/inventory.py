"""Estágios de cada regra: cadastrada, carregada, implementada, executável, executada.

- cadastrada: existe num arquivo de regra listado pelo perfil;
- carregada: passou pela validação do carregador (`load_profile`);
- implementada: a verificação declarada em `check` existe no motor;
- executável: ligada e sem lacunas no critério único (`execution_gaps`);
- executada: o motor chamou a verificação num diagnóstico.

Cada estágio contém o seguinte. Só a função compartilhada decide o que é
implementado e executável; aqui nada é testado por conta própria.
"""
from __future__ import annotations

import json

from .loader import ROOT, PROFILES_DIR
from .verification import can_execute, is_implemented

RAN = {"conform", "nonconform", "unverifiable", "not_applicable"}


def registered_rule_ids(profile_id: str) -> list[str]:
    """IDs nos arquivos de regra do perfil, lidos sem validação."""
    for path in PROFILES_DIR.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["id"] == profile_id:
            ids = []
            for rel in data["rule_files"]:
                ids += [r["id"] for r in json.loads((ROOT / rel).read_text(encoding="utf-8"))["rules"]]
            return ids
    raise KeyError(profile_id)


def rule_stages(profile: dict, diagnosis: dict | None = None) -> list[dict]:
    ran = set()
    if diagnosis is not None:
        ran = {r["rule_id"] for r in diagnosis["rule_results"] if r["status"] in RAN}
    out = []
    for rule in profile["rules"]:
        out.append({
            "rule_id": rule["id"],
            "check": rule["check"],
            "loaded": True,
            "implemented": is_implemented(rule),
            "executable": can_execute(rule),
            "executed": rule["id"] in ran if diagnosis is not None else None,
        })
    return out
