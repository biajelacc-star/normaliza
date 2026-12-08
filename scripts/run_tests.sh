#!/usr/bin/env bash
# TEST-001: roda a suíte e guarda log, contagem e duração reais em reports/.
# Uso: scripts/run_tests.sh            (backend)
#      NORMALIZA_E2E=1 scripts/run_tests.sh   (inclui o teste de interface)
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p reports
stamp=$(date -u +%Y%m%dT%H%M%SZ)
log="reports/pytest_${stamp}.log"
python3 -m pytest -o addopts="" -rA --junitxml=reports/pytest.xml "$@" 2>&1 | tee "$log"
status=${PIPESTATUS[0]}
echo
echo "Resumo: $(tail -n 1 "$log")"
echo "Log: $log  ·  JUnit: reports/pytest.xml  ·  commit $(git rev-parse --short HEAD 2>/dev/null || echo '?')"
exit "$status"
