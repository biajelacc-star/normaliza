"""Botão Dar feedback: oculto sem destino aprovado, visível só com link https.

O app não inventa formulário. Sem NORMALIZA_FEEDBACK_URL válida, a API
devolve feedback_url nulo e a interface não mostra o botão.
"""
import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("NORMALIZA_STORAGE", str(tmp_path))
    monkeypatch.setenv("NORMALIZA_RATE_LIMIT", "0")
    monkeypatch.delenv("NORMALIZA_FEEDBACK_URL", raising=False)
    import api.main as main

    importlib.reload(main)
    yield TestClient(main.app), main, monkeypatch
    monkeypatch.delenv("NORMALIZA_FEEDBACK_URL", raising=False)
    importlib.reload(main)


def test_sem_destino_botao_fica_oculto(client):
    c, main, _ = client
    assert main.feedback_url() is None
    assert c.get("/api/auth/status").json()["feedback_url"] is None


def test_destino_https_aparece_no_status(client):
    c, main, monkeypatch = client
    monkeypatch.setenv("NORMALIZA_FEEDBACK_URL", "https://formulario.exemplo.br/feedback")
    assert main.feedback_url() == "https://formulario.exemplo.br/feedback"
    assert c.get("/api/auth/status").json()["feedback_url"] == "https://formulario.exemplo.br/feedback"


@pytest.mark.parametrize(
    "valor",
    [
        "",
        "   ",
        "http://formulario.exemplo.br/feedback",
        "javascript:alert(1)",
        "https://usuario:senha@formulario.exemplo.br/feedback",
        "formulario.exemplo.br/feedback",
    ],
)
def test_destino_invalido_nao_vira_botao(client, valor):
    _, main, monkeypatch = client
    monkeypatch.setenv("NORMALIZA_FEEDBACK_URL", valor)
    assert main.feedback_url() is None
