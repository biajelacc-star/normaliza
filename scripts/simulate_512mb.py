"""Simula localmente o plano gratuito (512 MB) antes de qualquer deploy.

    python3 scripts/simulate_512mb.py

Sobe a API em modo convidado com as mesmas variáveis do render.yaml, entra
com uma senha só de teste, diagnostica um documento grande sintético e gera
cópia corrigida com PDF de um documento com problemas, medindo tempo e
memória.

Limite de memória: onde há cgroup/systemd utilizável, prefira rodar este
script dentro dele. Sem isso, o script amostra o RSS de toda a árvore de
processos do servidor a cada 100 ms e encerra o servidor se passar de
512 MB, imitando o corte do plano gratuito. É uma simulação declarada, não
uma garantia: CPU do plano gratuito também é fracionada e aqui não é.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "tests" / "fixtures")]
LIMIT_MB = 512


def _tree_rss_mb(root_pid: int) -> float:
    children: dict[int, list[int]] = {}
    rss: dict[int, int] = {}
    for entry in Path("/proc").glob("[0-9]*"):
        try:
            stat = (entry / "stat").read_text().split()
            pid, ppid = int(stat[0]), int(stat[3])
            status = (entry / "status").read_text()
        except (OSError, ValueError, IndexError):
            continue
        children.setdefault(ppid, []).append(pid)
        for line in status.splitlines():
            if line.startswith("VmRSS:"):
                rss[pid] = int(line.split()[1])  # kB
    total, stack = 0, [root_pid]
    while stack:
        pid = stack.pop()
        total += rss.get(pid, 0)
        stack.extend(children.get(pid, []))
    return total / 1024


class Watchdog(threading.Thread):
    def __init__(self, proc: subprocess.Popen):
        super().__init__(daemon=True)
        self.proc = proc
        self.peak_mb = 0.0
        self.exceeded = False
        self._stop = threading.Event()

    def run(self) -> None:
        while not self._stop.wait(0.1):
            if self.proc.poll() is not None:
                return
            self.peak_mb = max(self.peak_mb, _tree_rss_mb(self.proc.pid))
            if self.peak_mb > LIMIT_MB:
                self.exceeded = True
                self.proc.kill()
                return

    def stop(self) -> None:
        self._stop.set()


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> int:
    from builders import build_problem_tcc
    from difficult_builder import build_large_tcc

    port = _free_port()
    base = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory(prefix="normaliza_512mb_") as tmp:
        env = dict(
            os.environ,
            NORMALIZA_STORAGE=tmp,
            NORMALIZA_GUEST_MODE="1",
            NORMALIZA_GUEST_PASSWORD="senha-so-para-simulacao-local",
            NORMALIZA_COOKIE_SECURE="0",
            NORMALIZA_EPHEMERAL_STORAGE="1",
            NORMALIZA_RETENTION_HOURS="6",
            NORMALIZA_PROCESSING_CONCURRENCY="1",
            NORMALIZA_RENDER_CONCURRENCY="1",
            NORMALIZA_SANDBOX="1",
            NORMALIZA_PROCESS_TIMEOUT_S="120",
            NORMALIZA_PROCESS_MEMORY_MB="1024",
            NORMALIZA_PDF_TIMEOUT_S="120",
            NORMALIZA_PDF_DEGRADATION="1",
            NORMALIZA_RATE_LIMIT="0",
        )
        proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "api.main:app", "--host", "127.0.0.1",
             "--port", str(port), "--workers", "1"],
            cwd=ROOT / "backend", env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        watchdog = Watchdog(proc)
        watchdog.start()
        result: dict = {"limit_mb": LIMIT_MB}
        try:
            cookie = _login(base)
            result["guest_login"] = "ok"
            large = build_large_tcc()
            start = time.perf_counter()
            doc = _upload(base, cookie, "grande.docx", large)
            result["large_doc_kb"] = round(len(large) / 1024)
            result["diagnosis_s"] = round(time.perf_counter() - start, 2)
            result["large_outline"] = len(doc["structure"]["outline"])
            problem = _upload(base, cookie, "problemas.docx", build_problem_tcc())
            safe = [f["id"] for f in problem["diagnosis"]["findings"]
                    if f["automation"] == "safe" and f["fix"]]
            result["safe_fixes"] = len(safe)
            start = time.perf_counter()
            revision = _revision(base, cookie, problem["meta"]["id"], safe)
            result["correction_pdf_s"] = round(time.perf_counter() - start, 2)
            render = revision.get("render") or {}
            result["pdf_ok"] = render.get("ok")
            result["pdf_degraded"] = bool(render.get("degraded"))
            result["pdf_pages"] = render.get("pages")
            result["files"] = revision["files"]
            result["integrity_ok"] = revision["integrity"]["ok"]
        finally:
            watchdog.stop()
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=20)
        result["peak_rss_mb"] = round(watchdog.peak_mb, 1)
        result["exceeded_512mb"] = watchdog.exceeded
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if watchdog.exceeded else 0


def _request(base: str, path: str, cookie: str = "", body: bytes | None = None,
             content_type: str = "application/json") -> tuple[dict, str]:
    headers = {"Content-Type": content_type}
    if cookie:
        headers["Cookie"] = cookie
    req = urllib.request.Request(base + path, data=body, headers=headers,
                                 method="POST" if body is not None else "GET")
    with urllib.request.urlopen(req, timeout=300) as res:
        return json.loads(res.read() or b"{}"), res.headers.get("Set-Cookie", "")


def _login(base: str) -> str:
    for _ in range(100):
        try:
            _request(base, "/api/health")
            break
        except OSError:
            time.sleep(0.3)
    _, set_cookie = _request(base, "/api/auth/login",
                             body=json.dumps({"password": "senha-so-para-simulacao-local"}).encode())
    return set_cookie.split(";")[0]


def _upload(base: str, cookie: str, name: str, data: bytes) -> dict:
    boundary = "normaliza512mb"
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{name}\"\r\n"
        "Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    doc, _ = _request(base, "/api/documents", cookie, body, f"multipart/form-data; boundary={boundary}")
    return doc


def _revision(base: str, cookie: str, doc_id: str, finding_ids: list[str]) -> dict:
    revision, _ = _request(base, f"/api/documents/{doc_id}/revisions", cookie,
                           json.dumps({"finding_ids": finding_ids}).encode())
    return revision


if __name__ == "__main__":
    sys.exit(main())
