"""TEST-001: fluxo pela interface real (Next.js + API), com Playwright.

Roda só com NORMALIZA_E2E=1, porque precisa do build do frontend
(`npm run build` em frontend/), de Node e do navegador do Playwright.
Usa o perfil real: confirma que, sem conferência humana, só a verificação
técnica aparece e os avisos de abrangência ficam visíveis.
"""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(os.environ.get("NORMALIZA_E2E") != "1", reason="defina NORMALIZA_E2E=1 para rodar")


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait(port: int, timeout: float = 60) -> None:
    end = time.time() + timeout
    while time.time() < end:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.3)
    raise RuntimeError(f"porta {port} não abriu")


@pytest.fixture()
def servers(tmp_path):
    api_port, web_port = _free_port(), _free_port()
    env = dict(os.environ, NORMALIZA_STORAGE=str(tmp_path), NORMALIZA_CORS=f"http://localhost:{web_port}",
               NEXT_PUBLIC_API_URL=f"http://localhost:{api_port}", NEXT_TELEMETRY_DISABLED="1")
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "api.main:app", "--port", str(api_port)],
                           cwd=ROOT / "backend", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # NEXT_PUBLIC_* é embutido no build: recompila apontando para a API de teste
    subprocess.run(["npx", "next", "build"], cwd=ROOT / "frontend", env=env, check=True, capture_output=True)
    web = subprocess.Popen(["npx", "next", "start", "-p", str(web_port)], cwd=ROOT / "frontend", env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        _wait(api_port)
        _wait(web_port)
        yield f"http://localhost:{web_port}"
    finally:
        for proc in (web, api):
            proc.terminate()
            proc.wait(timeout=20)


def test_upload_shows_gate_and_scope_notice(servers, problem_bytes, tmp_path):
    from playwright.sync_api import sync_playwright

    docx = tmp_path / "tcc.docx"
    docx.write_bytes(problem_bytes)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(servers)
        page.wait_for_load_state("networkidle")
        page.set_input_files("input[type=file]", str(docx))
        page.click("text=Confirmar perfil e analisar")
        page.wait_for_selector("text=Selecionar todas as correções seguras", timeout=60_000)
        body = page.inner_text("body")
        browser.close()
    assert not errors, errors
    assert "não inclui exigências do seu curso" in body
    assert "aguardam conferência humana" in body
    assert "UFMG-PAG-007" in body          # verificação técnica aparece
    assert "UFMG-PAG-002" not in body      # regra normativa sem conferência não aparece
