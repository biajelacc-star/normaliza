"""TEST-001: fluxo pela interface real (Next.js + API), com Playwright.

Roda só com NORMALIZA_E2E=1, porque precisa do build do frontend
(`npm run build` em frontend/), de Node e do navegador do Playwright.
Usa o perfil real: confirma que as 23 regras normativas conferidas e a
verificação técnica aparecem, e que os avisos de abrangência ficam visíveis.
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


@pytest.fixture(scope="module")
def storage(tmp_path_factory):
    return tmp_path_factory.mktemp("storage")


@pytest.fixture(scope="module")
def servers(storage):
    tmp_path = storage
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
    """Perfil real: o usuário vê o que foi e o que não foi aplicado, e baixa o relatório."""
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
        page.wait_for_selector("text=23 regras das Diretrizes UFMG conferidas e ativas", timeout=30_000)
        notice = page.inner_text("section[aria-label='Sobre esta versão']")
        page.click("text=Detalhes desta versão")
        notice_detail = page.inner_text("section[aria-label='Sobre esta versão']")
        page.set_input_files("input[type=file]", str(docx))
        page.click("text=Confirmar perfil e analisar")
        page.wait_for_selector("text=Selecionar todas as correções seguras", timeout=60_000)
        page.click("text=Verificações deste diagnóstico")
        body = page.inner_text("body")
        findings_list = page.inner_text("aside")
        assert not page.is_disabled("text=Selecionar todas as correções seguras")  # há correção segura disponível
        with page.expect_download() as dl:
            page.click("text=Baixar relatório do diagnóstico")
        report = Path(dl.value.path()).read_text(encoding="utf-8")
        browser.close()
    assert not errors, errors
    assert "Nenhuma ocorrência desta análise tem correção automática" not in body
    assert "24 aplicada(s), 2 não aplicada(s)" in body
    assert "decisão registrada" in body
    assert "Verificação não implementada no motor" in body
    assert "parágrafo(s) dentro de tabelas" in body  # elemento não avaliado, declarado
    assert "## Limitações desta análise" in report
    assert "23 regras das Diretrizes UFMG conferidas e ativas" in notice
    assert "mais 1 verificação técnica" in notice
    assert "2 regras não são aplicadas, por conferência, decisão ou implementação pendente" in notice
    assert "Regras normativas ativas: UFMG-PAG-001" in notice_detail and "UFMG-CIT-002" in notice_detail
    assert "2 regra(s) cadastrada(s) não são aplicadas" in notice_detail and "Ficha catalográfica" in notice_detail
    assert "não garante aprovação acadêmica" in notice and "apagados automaticamente em 24 h" in notice_detail
    assert "não inclui exigências do seu curso" in body
    assert "2 regra(s) não foram aplicadas, por conferência, decisão ou implementação pendente" in body
    assert "UFMG-PAG-007" in findings_list          # verificação técnica gera ocorrência
    assert "UFMG-PAG-002" in findings_list          # regra normativa conferida e ativa também
    assert "UFMG-TIT-001" in findings_list          # primária numerada errada gera ocorrência
    assert "UFMG-TIT-001" in body


def test_user_reviews_chooses_and_exports_corrected_copy(servers, storage, problem_bytes, tmp_path):
    """Fluxo de correção pela interface, com conferência humana SIMULADA.

    Para exercitar também as regras ainda desligadas na tela de correção, o teste
    troca o diagnóstico guardado pela API pelo da simulação (só neste armazenamento
    temporário); a cópia é gerada pela API real, com a conferência do PDF."""
    import json

    from playwright.sync_api import sync_playwright

    from conftest import analyze_simulated

    docx = tmp_path / "tcc.docx"
    docx.write_bytes(problem_bytes)
    simulated = analyze_simulated("tcc.docx", problem_bytes)

    def swap(route):
        # o navegador não expõe o corpo multipart com o arquivo; o teste envia o mesmo
        # arquivo direto à API real e devolve à página a resposta com o diagnóstico simulado
        import urllib.request
        import uuid

        b = uuid.uuid4().hex
        body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"tcc.docx\"\r\n\r\n").encode() \
            + problem_bytes + f"\r\n--{b}--\r\n".encode()
        req = urllib.request.Request(route.request.url, body, {"Content-Type": f"multipart/form-data; boundary={b}"})
        data = json.loads(urllib.request.urlopen(req).read())
        (storage / data["meta"]["id"] / "diagnosis.json").write_text(json.dumps(simulated["diagnosis"]), encoding="utf-8")
        data["diagnosis"] = simulated["diagnosis"]
        # a interface envia o cookie de sessão (credentials: include), então a
        # resposta simulada precisa ecoar a origem, "*" não serve com credenciais
        route.fulfill(status=200, json=data, headers={
            "Access-Control-Allow-Origin": route.request.headers.get("origin", "*"),
            "Access-Control-Allow-Credentials": "true",
        })

    findings = simulated["diagnosis"]["findings"]
    margin = next(f for f in findings if f["rule_id"] == "UFMG-PAG-002")
    font = next(f for f in findings if f["rule_id"] == "UFMG-TIP-001")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/api/documents", lambda route: swap(route) if route.request.method == "POST" else route.continue_())
        page.goto(servers)
        page.wait_for_load_state("networkidle")
        page.set_input_files("input[type=file]", str(docx))
        page.click("text=Confirmar perfil e analisar")
        page.wait_for_selector(f"[aria-label='Autorizar correção {margin['id']}']", timeout=60_000)

        # alternativa: a caixa só libera depois da escolha
        font_box = page.locator(f"[aria-label='Autorizar correção {font['id']}']")
        assert font_box.is_disabled()
        page.locator("button", has_text=font["rule_title"]).first.click()
        page.get_by_label("Arial", exact=False).first.check()
        assert font_box.is_checked()
        page.locator(f"[aria-label='Autorizar correção {margin['id']}']").check()
        page.click("text=Gerar cópia corrigida (2 autorizadas)")
        page.wait_for_selector("text=Cópia corrigida gerada", timeout=180_000)
        panel = page.inner_text("section[aria-live=polite]")
        with page.expect_download() as dl:
            page.click("text=Baixar DOCX")
        assert Path(dl.value.path()).read_bytes()[:2] == b"PK"
        page.screenshot(path=str(tmp_path / "correcao.png"), full_page=True)
        browser.close()
    assert not errors, errors
    assert "2 correção(ões) aplicada(s)" in panel and "opção escolhida por você" in panel
    assert "Arial" in panel and "PDF para conferência" in panel


def test_ipad_layout_upload_and_results(servers, problem_bytes, tmp_path):
    """iPad (viewport, toque e agente do Safari), emulado no Chromium: o motor WebKit
    não está disponível neste ambiente, então isto NÃO substitui um teste no Safari real."""
    from playwright.sync_api import sync_playwright

    docx = tmp_path / "tcc.docx"
    docx.write_bytes(problem_bytes)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ipad = {k: v for k, v in p.devices["iPad (gen 7)"].items() if k != "default_browser_type"}
        context = browser.new_context(**ipad)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        overflow = "() => document.scrollingElement.scrollWidth - window.innerWidth"
        page.goto(servers)
        page.wait_for_selector("text=23 regras das Diretrizes UFMG conferidas e ativas", timeout=30_000)
        assert page.evaluate(overflow) <= 1
        page.set_input_files("input[type=file]", str(docx))
        page.tap("text=Confirmar perfil e analisar")
        page.wait_for_selector("text=Verificações deste diagnóstico", timeout=60_000)
        assert page.evaluate(overflow) <= 1
        assert page.is_visible("text=Baixar relatório do diagnóstico")
        page.screenshot(path=str(tmp_path / "ipad.png"), full_page=True)
        browser.close()
    assert not errors, errors
