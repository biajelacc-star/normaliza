"""scripts/check_production.py recusa configurações inseguras."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _mod():
    spec = importlib.util.spec_from_file_location("check_production", ROOT / "scripts" / "check_production.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


GOOD = {"NORMALIZA_STORAGE": "/var/lib/normaliza/documents", "NORMALIZA_RETENTION_HOURS": "24",
        "NORMALIZA_CORS": "https://normaliza.exemplo.br", "NORMALIZA_SANDBOX": "1", "NORMALIZA_RATE_LIMIT": "20/600",
        "NEXT_PUBLIC_API_URL": "https://normaliza.exemplo.br"}


def _failed(env):
    return {name for name, ok, _ in _mod().checks(env) if not ok}


def test_good_configuration_passes():
    assert _failed(GOOD) == set()


def test_development_defaults_are_refused():
    failed = _failed({})
    assert {"Armazenamento fora do repositório", "CORS só para a origem real, em https",
            "Frontend aponta para a API em https"} <= failed


def test_wildcard_cors_disabled_retention_and_sandbox_are_refused():
    failed = _failed({**GOOD, "NORMALIZA_CORS": "*", "NORMALIZA_RETENTION_HOURS": "0", "NORMALIZA_SANDBOX": "0",
                      "NORMALIZA_RATE_LIMIT": "0"})
    assert {"CORS só para a origem real, em https", "Retenção automática ativa (até 72 h)",
            "Leitura isolada (sandbox) ligada", "Limite de requisições ligado"} <= failed


def test_example_env_file_passes_and_holds_no_secret():
    env = {}
    for line in (ROOT / "deploy.env.example").read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    assert _failed(env) == set()
    assert not any(k for k in env if "PASS" in k or "SECRET" in k or "TOKEN" in k)
