import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "tests" / "fixtures")]

from builders import build_conforming_tcc, build_problem_tcc  # noqa: E402
from pipeline import analyze_bytes  # noqa: E402
from rules_engine.loader import load_profile  # noqa: E402

SIMULATION_TAG = "__SIMULACAO_DE_TESTE"


def test_pages(printed=8, pdf=10) -> dict:
    """Páginas FICTÍCIAS para testes (nunca dados reais de fonte)."""
    return {
        "page_printed": {"status": "recorded", "value": printed, "note": "dado fictício de teste"},
        "page_pdf": {"status": "recorded", "value": pdf, "note": "dado fictício de teste"},
    }


test_pages.__test__ = False  # não é teste do pytest


def simulated_verified_profile(profile_id: str = "UFMG_TCC_GRADUACAO") -> dict:
    """Cópia em memória do perfil em que as regras com fonte localizada são
    tratadas como conferidas por pessoa.

    Serve SOMENTE para testar a lógica das verificações e correções. Os
    arquivos de regra não são alterados, o perfil recebe um ID marcado como
    simulação e a trava do motor continua valendo para o perfil real (ver
    tests/rules_engine/)."""
    profile = deepcopy(load_profile(profile_id))
    profile["id"] = profile["id"] + SIMULATION_TAG
    for rule in profile["rules"]:
        if rule["validation"]["status"] in ("source_located", "human_verified"):
            rule["validation"] = dict(rule["validation"], status="human_verified", verified_by="SIMULAÇÃO",
                                      method="SIMULAÇÃO DE TESTE — não é conferência real")
            rule["source"] = dict(rule["source"], excerpt="SIMULAÇÃO DE TESTE", excerpt_verified=True,
                                  section=rule["source"].get("section") or "simulação", **test_pages(1, 1))
            rule["normative_force_confirmed"] = True
            rule["enabled"] = True
    return profile


def analyze_simulated(filename: str, data: bytes) -> dict:
    return analyze_bytes(filename, data, profile=simulated_verified_profile())


@pytest.fixture(scope="session")
def problem_bytes() -> bytes:
    return build_problem_tcc()


@pytest.fixture(scope="session")
def conform_bytes() -> bytes:
    return build_conforming_tcc()


@pytest.fixture(scope="session")
def problem(problem_bytes):
    """Diagnóstico do TCC com problemas, com conferência humana SIMULADA."""
    return analyze_simulated("tcc_problemas.docx", problem_bytes)


@pytest.fixture(scope="session")
def conform(conform_bytes):
    """Diagnóstico do TCC conforme, com conferência humana SIMULADA."""
    return analyze_simulated("tcc_conforme.docx", conform_bytes)


def findings(result, rule_id):
    return [f for f in result["diagnosis"]["findings"] if f["rule_id"] == rule_id]


def para_indexes(finding):
    return [p["index"] for p in finding["location"]["paragraphs"]]


def para_by_text(result_structure_source_bytes, startswith):
    """Índice do primeiro parágrafo cujo texto começa com `startswith`."""
    from document_analyzer.structure import analyze
    from document_processor.ooxml import DocxPackage

    model = analyze(DocxPackage.from_bytes(result_structure_source_bytes))
    return next(p for p in model.paragraphs if p.text.startswith(startswith))
