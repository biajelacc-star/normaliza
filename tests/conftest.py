import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "tests" / "fixtures")]

from builders import build_conforming_tcc, build_problem_tcc  # noqa: E402
from pipeline import analyze_bytes  # noqa: E402


@pytest.fixture(scope="session")
def problem_bytes() -> bytes:
    return build_problem_tcc()


@pytest.fixture(scope="session")
def conform_bytes() -> bytes:
    return build_conforming_tcc()


@pytest.fixture(scope="session")
def problem(problem_bytes):
    return analyze_bytes("tcc_problemas.docx", problem_bytes)


@pytest.fixture(scope="session")
def conform(conform_bytes):
    return analyze_bytes("tcc_conforme.docx", conform_bytes)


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
