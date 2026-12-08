import pytest

import pipeline
from correction_engine.apply import CorrectionRejected
from export_engine.render import libreoffice_available
from pipeline import correct_bytes

needs_lo = pytest.mark.skipif(not libreoffice_available(), reason="LibreOffice ausente")


def _ids(problem):
    return [f["id"] for f in problem["diagnosis"]["findings"] if f["fix"]]


@needs_lo
def test_revised_pdf_renders_and_matches_original(problem, problem_bytes):
    out = correct_bytes(problem_bytes, problem["diagnosis"], _ids(problem), render=True)
    rd = out["render"]
    assert rd["ok"], rd
    assert rd["pdf_bytes"][:4] == b"%PDF"
    assert rd["pages"] >= 3  # inclui a seção em paisagem
    assert rd["text_coverage"] >= 0.95
    names = {c["name"]: c for c in rd["checks"]}
    assert names["Mesmo número de imagens no PDF do original e da cópia"]["ok"]


def test_render_failure_blocks_export(problem, problem_bytes, monkeypatch):
    monkeypatch.setattr(pipeline, "render_pdf", lambda data: {"ok": False, "error": "simulado"})
    with pytest.raises(CorrectionRejected) as exc:
        correct_bytes(problem_bytes, problem["diagnosis"], _ids(problem), render=True)
    assert "inconclusiva" in exc.value.message


def test_inconclusive_image_check_blocks_export(problem, problem_bytes, monkeypatch):
    fake = {"ok": True, "pdf_bytes": b"%PDF", "pages": 3, "text": " ".join(["moda"] * 50), "images": None}
    monkeypatch.setattr(pipeline, "render_pdf", lambda data: dict(fake))
    with pytest.raises(CorrectionRejected) as exc:
        correct_bytes(problem_bytes, problem["diagnosis"], _ids(problem), render=True)
    failed = [c["name"] for c in exc.value.details["checks"] if not c["ok"]]
    assert any("imagens" in n for n in failed)


def test_lost_image_in_render_blocks_export(problem, problem_bytes, monkeypatch):
    calls = iter([{"images": 1}, {"images": 0}])

    def fake(data):
        base = {"ok": True, "pdf_bytes": b"%PDF", "pages": 3, "text": "", "images": 0}
        base.update(next(calls))
        return base

    monkeypatch.setattr(pipeline, "render_pdf", fake)
    with pytest.raises(CorrectionRejected):
        correct_bytes(problem_bytes, problem["diagnosis"], _ids(problem), render=True)


def test_explicit_no_render_is_marked_unverified(problem, problem_bytes):
    out = correct_bytes(problem_bytes, problem["diagnosis"], _ids(problem), render=False)
    assert out["render"]["ok"] is None and "não" in out["render"]["note"]


# ------------------------------------------------- limites da renderização
@needs_lo
def test_render_reports_resource_limits(problem_bytes):
    from export_engine.render import render_pdf

    rd = render_pdf(problem_bytes)
    assert rd["ok"] and rd["resource_limits"]["memory_mb"] >= 1024


@needs_lo
def test_render_output_size_limit_fails_closed(problem, problem_bytes, monkeypatch):
    import export_engine.render as render

    monkeypatch.setattr(render, "RENDER_MAX_FILE_MB", 0)  # o LibreOffice não consegue gravar o PDF
    with pytest.raises(CorrectionRejected):
        correct_bytes(problem_bytes, problem["diagnosis"], _ids(problem), render=True)


@needs_lo
def test_busy_renderer_fails_closed(problem, problem_bytes, monkeypatch):
    import threading

    import export_engine.render as render

    full = threading.BoundedSemaphore(1)
    full.acquire()
    monkeypatch.setattr(render, "_RENDER_SLOTS", full)
    monkeypatch.setattr(render, "RENDER_QUEUE_WAIT_S", 0.1)
    with pytest.raises(CorrectionRejected) as exc:
        correct_bytes(problem_bytes, problem["diagnosis"], _ids(problem), render=True)
    assert any("ocupado" in c["detail"] for c in exc.value.details["checks"])
