"""Segurança de produção: processo isolado com limites de tempo, CPU e memória."""
import time

import pytest

import sandbox_helpers as h
from correction_engine.apply import CorrectionRejected
from security.limits import Limits, ProcessingLimitExceeded, run_limited
from security.upload_validation import UploadRejected

FAST = Limits(timeout_s=30, memory_mb=1024, cpu_s=20)


def test_returns_result():
    assert run_limited(h.add, 2, 3, limits=FAST) == 5


def test_large_result_crosses_the_pipe():
    assert len(run_limited(h.big_result, limits=FAST)) == 40 * 1024 * 1024


def test_wall_clock_timeout_kills_the_child():
    start = time.time()
    with pytest.raises(ProcessingLimitExceeded) as exc:
        run_limited(h.sleep_forever, limits=Limits(timeout_s=3, memory_mb=1024, cpu_s=20))
    assert exc.value.code == "timeout"
    assert time.time() - start < 15


def test_memory_limit():
    with pytest.raises(ProcessingLimitExceeded) as exc:
        run_limited(h.eat_memory, limits=Limits(timeout_s=60, memory_mb=600, cpu_s=30))
    assert exc.value.code == "memory"
    assert "memória" in exc.value.message


def test_cpu_limit():
    with pytest.raises(ProcessingLimitExceeded) as exc:
        run_limited(h.burn_cpu, limits=Limits(timeout_s=60, memory_mb=1024, cpu_s=2))
    assert exc.value.code == "cpu"


def test_domain_errors_cross_intact():
    with pytest.raises(UploadRejected) as up:
        run_limited(h.reject_upload, limits=FAST)
    assert up.value.code == "too_large" and up.value.message == "mensagem original"
    with pytest.raises(CorrectionRejected) as cr:
        run_limited(h.reject_correction, limits=FAST)
    assert cr.value.details["checks"][0]["name"] == "x"


def test_pipeline_in_sandbox_matches_direct_run(problem_bytes):
    from conftest import simulated_verified_profile
    from pipeline import analyze_bytes, correct_bytes

    profile = simulated_verified_profile()
    direct = analyze_bytes("t.docx", problem_bytes, profile=profile)
    isolated = analyze_bytes("t.docx", problem_bytes, profile=profile, sandbox=True)
    strip = lambda r: [{k: v for k, v in f.items()} for f in r["diagnosis"]["findings"]]  # noqa: E731
    assert strip(direct) == strip(isolated)
    ids = [f["id"] for f in direct["diagnosis"]["findings"] if f["fix"]]
    a = correct_bytes(problem_bytes, direct["diagnosis"], ids, render=False)
    b = correct_bytes(problem_bytes, direct["diagnosis"], ids, render=False, sandbox=True)
    assert a["revised_bytes"] == b["revised_bytes"] and b["integrity"]["ok"]
