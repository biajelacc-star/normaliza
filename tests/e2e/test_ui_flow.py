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
        page.wait_for_selector("text=Regras normativas conferidas e ativas", timeout=30_000)
        notice = page.inner_text("section[aria-label='Sobre esta versão']")
        page.set_input_files("input[type=file]", str(docx))
        page.click("text=Confirmar perfil e analisar")
        page.wait_for_selector("text=Selecionar todas as correções seguras", timeout=60_000)
        page.click("text=Verificações deste diagnóstico")
        body = page.inner_text("body")
        findings_list = page.inner_text("aside")
        assert page.is_disabled("text=Selecionar todas as correções seguras")
        with page.expect_download() as dl:
            page.click("text=Baixar relatório do diagnóstico")
        report = Path(dl.value.path()).read_text(encoding="utf-8")
        browser.close()
    assert not errors, errors
    assert "Nenhuma ocorrência desta análise tem correção automática" in body
    assert "1 aplicada(s), 25 não aplicada(s)" in body
    assert "Regra ainda não validada por conferência humana" in body or "registro está incompleto" in body
    assert "Verificação não implementada no motor" in body
    assert "parágrafo(s) dentro de tabelas" in body  # elemento não avaliado, declarado
    assert "## Limitações desta análise" in report
    assert "nenhuma ainda" in notice and "seções com configuração distinta" in notice
    assert "25 regra(s) cadastrada(s) aguardam conferência" in notice
    assert "não garante aprovação acadêmica" in notice and "apagados automaticamente em 24 h" in notice
    assert "não inclui exigências do seu curso" in body
    assert "aguardam conferência humana" in body
    assert "UFMG-PAG-007" in findings_list          # verificação técnica gera ocorrência
    assert "UFMG-PAG-002" not in findings_list      # regra normativa sem conferência não gera ocorrência
    assert "UFMG-PAG-002 Margem superior" in body   # ...mas aparece entre as não aplicadas, com o motivo


def test_user_reviews_chooses_and_exports_corrected_copy(servers, storage, problem_bytes, tmp_path):
    """Fluxo de correção pela interface, com conferência humana SIMULADA.

    O perfil real não tem regra normativa conferida, então a interface nunca
    recebe ocorrência corrigível. Para exercitar a tela de correção, o teste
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
        route.fulfill(status=200, json=data, headers={"Access-Control-Allow-Origin": "*"})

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
        page.wait_for_selector("text=Regras normativas conferidas e ativas", timeout=30_000)
        assert page.evaluate(overflow) <= 1
        page.set_input_files("input[type=file]", str(docx))
        page.tap("text=Confirmar perfil e analisar")
        page.wait_for_selector("text=Verificações deste diagnóstico", timeout=60_000)
        assert page.evaluate(overflow) <= 1
        assert page.is_visible("text=Baixar relatório do diagnóstico")
        page.screenshot(path=str(tmp_path / "ipad.png"), full_page=True)
        browser.close()
    assert not errors, errors


def test_apoie_page_copy_key_responsive_and_no_external_requests(servers):
    """Página Apoie: texto, chave copiada exata, sem formulário, sem requisição externa,
    sem rolagem horizontal em celular, iPad (emulados no Chromium) e computador."""
    from urllib.parse import urlparse

    from playwright.sync_api import sync_playwright

    key = "f43e3f62-ad8e-4a06-a1d4-b1bae5a37d5c"
    origin = urlparse(servers).netloc
    with sync_playwright() as p:
        browser = p.chromium.launch()
        # entrada pelo rodapé da tela principal
        page = browser.new_page()
        page.goto(servers)
        page.click("footer >> text=Apoie o NORMALIZA")
        page.wait_for_url("**/comunidade/apoie")
        page.close()
        for name, opts in (("desktop", {"viewport": {"width": 1440, "height": 900}}),
                           ("ipad", {k: v for k, v in p.devices["iPad (gen 7)"].items() if k != "default_browser_type"}),
                           ("iphone", {k: v for k, v in p.devices["iPhone 13"].items() if k != "default_browser_type"})):
            ctx = browser.new_context(**opts, permissions=["clipboard-read", "clipboard-write"])
            page = ctx.new_page()
            hosts, errors = set(), []
            page.on("request", lambda r: hosts.add(urlparse(r.url).netloc))
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(servers.rstrip("/") + "/comunidade/apoie")
            page.wait_for_load_state("networkidle")
            body = page.inner_text("main")
            assert "O acesso às funcionalidades não depende de doações." in body, name
            assert "O valor é livre" in body and "BIANCA JESSICA L CUNHA" in body, name
            assert page.locator("form, input, textarea").count() == 0, name
            assert page.evaluate("() => document.scrollingElement.scrollWidth - window.innerWidth") <= 1, name
            assert page.inner_text("[data-testid=pix-key]").strip() == key
            if name == "desktop":
                page.click("text=Copiar chave Pix")
                page.wait_for_selector("text=Chave copiada")
                assert page.evaluate("() => navigator.clipboard.readText()") == key
            qr = page.locator("[data-testid=pix-qr]")
            if qr.count():
                box = qr.bounding_box()
                assert box["width"] >= 200 and abs(box["width"] - box["height"]) <= 2, name
                assert qr.get_attribute("alt").startswith("QR Code Pix estático"), name
            else:
                assert "O QR Code ainda não foi publicado" in body, name
            assert hosts <= {origin, urlparse(servers).netloc}, (name, hosts)  # nada fora do próprio site
            assert not errors, (name, errors)
            ctx.close()
        browser.close()
