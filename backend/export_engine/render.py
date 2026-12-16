"""Renderização DOCX -> PDF com LibreOffice isolado, e conferência do PDF.

Isolamento (SECURITY-001):
- perfil de usuário do LibreOffice próprio, num diretório temporário apagado ao fim;
- sem rede quando `unshare -n` está disponível (namespace de rede vazio);
  o resultado informa se o isolamento de rede foi aplicado;
- tempo limite.
Em produção, rodar também em contêiner sem rede e com limites de CPU/memória.
"""
from __future__ import annotations

import functools
import os
import re
import resource
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path

MIN_TEXT_COVERAGE = 0.95

# Limites da renderização (produção). Ajustáveis por ambiente.
RENDER_CPU_S = int(os.environ.get("NORMALIZA_RENDER_CPU_S", 120))
RENDER_MEMORY_MB = int(os.environ.get("NORMALIZA_RENDER_MEMORY_MB", 4096))
RENDER_MAX_FILE_MB = int(os.environ.get("NORMALIZA_RENDER_MAX_FILE_MB", 200))
RENDER_QUEUE_WAIT_S = float(os.environ.get("NORMALIZA_RENDER_QUEUE_WAIT_S", 60))
PDF_TOOL_TIMEOUT_S = float(os.environ.get("NORMALIZA_PDF_TOOL_TIMEOUT_S", 30))
# Tempo limite explícito da geração do PDF (por documento). No plano gratuito
# (512 MB, CPU fracionada) o valor vem do ambiente; estourar é falha de
# recurso, não de integridade, e a API pode degradar com honestidade.
RENDER_TIMEOUT_S = int(os.environ.get("NORMALIZA_PDF_TIMEOUT_S", 180))
_RENDER_SLOTS = threading.BoundedSemaphore(int(os.environ.get("NORMALIZA_RENDER_CONCURRENCY", 2)))


def _render_rlimits() -> None:  # roda no processo do LibreOffice, antes do exec
    for res, value in (
        (resource.RLIMIT_CPU, RENDER_CPU_S),
        (resource.RLIMIT_AS, RENDER_MEMORY_MB * 1024 * 1024),
        (resource.RLIMIT_FSIZE, RENDER_MAX_FILE_MB * 1024 * 1024),
    ):
        _soft, hard = resource.getrlimit(res)
        resource.setrlimit(res, (value if hard == resource.RLIM_INFINITY else min(value, hard), hard))


def libreoffice_available() -> bool:
    return shutil.which("soffice") is not None


@functools.lru_cache(maxsize=1)
def _netns_prefix() -> tuple[str, ...]:
    """Prefixo para rodar sem rede, se o sistema permitir."""
    if not shutil.which("unshare"):
        return ()
    for prefix in (("unshare", "-n"), ("unshare", "-rn")):
        try:
            if subprocess.run([*prefix, "true"], capture_output=True, timeout=10).returncode == 0:
                return prefix
        except Exception:  # noqa: BLE001
            continue
    return ()


def render_pdf(docx_bytes: bytes, timeout: int | None = None) -> dict:
    timeout = RENDER_TIMEOUT_S if timeout is None else timeout
    if not libreoffice_available():
        return {"ok": False, "error_code": "unavailable", "error": "LibreOffice não está instalado no servidor."}
    # Concorrência limitada: servidor ocupado = renderização inconclusiva (fail-closed)
    if not _RENDER_SLOTS.acquire(timeout=RENDER_QUEUE_WAIT_S):
        return {"ok": False, "error_code": "busy", "error": "Servidor ocupado com outras renderizações; tente de novo em alguns minutos."}
    try:
        return _render_pdf(docx_bytes, timeout)
    finally:
        _RENDER_SLOTS.release()


def _render_pdf(docx_bytes: bytes, timeout: int) -> dict:
    prefix = _netns_prefix()
    with tempfile.TemporaryDirectory(prefix="normaliza_render_") as tmp:
        tmpdir = Path(tmp)
        src = tmpdir / "documento.docx"
        src.write_bytes(docx_bytes)
        profile = tmpdir / "lo_profile"
        cmd = [
            *prefix, "soffice", f"-env:UserInstallation=file://{profile}", "--headless", "--norestore",
            "--nolockcheck", "--convert-to", "pdf", "--outdir", str(tmpdir), str(src),
        ]
        try:
            subprocess.run(cmd, capture_output=True, timeout=timeout, check=False, preexec_fn=_render_rlimits)
        except subprocess.TimeoutExpired:
            return {"ok": False, "error_code": "timeout", "error": f"Tempo limite de geração do PDF esgotado ({timeout} s)."}
        pdf = tmpdir / "documento.pdf"
        if not pdf.exists():
            return {"ok": False, "error_code": "no_pdf", "error": "O LibreOffice não gerou o PDF (pode ter faltado memória neste ambiente)."}
        data = pdf.read_bytes()
        pages = None
        if shutil.which("pdfinfo"):
            info = _pdf_tool(["pdfinfo", str(pdf)])
            m = re.search(r"Pages:\s+(\d+)", info or "")
            pages = int(m.group(1)) if m else None
        text = None
        if shutil.which("pdftotext"):
            text = _pdf_tool(["pdftotext", "-layout", str(pdf), "-"])
        images = None
        if shutil.which("pdfimages"):
            listing = _pdf_tool(["pdfimages", "-list", str(pdf)])
            images = None if listing is None else max(len([ln for ln in listing.splitlines() if ln.strip()]) - 2, 0)
        return {
            "ok": True, "pdf_bytes": data, "pages": pages, "text": text, "images": images,
            "network_isolated": bool(prefix),
            "resource_limits": {"cpu_s": RENDER_CPU_S, "memory_mb": RENDER_MEMORY_MB, "max_file_mb": RENDER_MAX_FILE_MB},
        }


def _pdf_tool(cmd: list[str]) -> str | None:
    """Ferramenta auxiliar do PDF com tempo limite curto; timeout = inconclusivo."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=PDF_TOOL_TIMEOUT_S).stdout
    except Exception:  # noqa: BLE001 - timeout ou falha vira conferência inconclusiva
        return None


def text_coverage(doc_paragraph_texts: list[str], pdf_text: str) -> float:
    """Fração das palavras do documento (≥4 letras) que aparecem no PDF extraído."""
    norm = lambda s: re.findall(r"[A-Za-zÀ-ÿ]{4,}", s.lower())  # noqa: E731
    doc_words = [x for t in doc_paragraph_texts for x in norm(t)]
    if not doc_words:
        return 1.0
    pdf_words = set(norm(pdf_text))
    return round(sum(1 for x in doc_words if x in pdf_words) / len(doc_words), 4)


def compare_renders(original: dict, revised: dict, revised_texts: list[str]) -> dict:
    """Conferência do PDF da cópia contra o do original. Inconclusivo = falha."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("PDF do original gerado", original.get("ok"), original.get("error", ""))
    add("PDF da cópia gerado", revised.get("ok"), revised.get("error", ""))
    if original.get("ok") and revised.get("ok"):
        if revised.get("text") is None:
            add("Texto da cópia presente no PDF", False, "pdftotext indisponível: conferência inconclusiva")
            coverage = None
        else:
            coverage = text_coverage(revised_texts, revised["text"])
            add(f"Texto da cópia presente no PDF (mínimo {MIN_TEXT_COVERAGE:.0%})", coverage >= MIN_TEXT_COVERAGE, f"{coverage:.1%}")
        if original.get("images") is None or revised.get("images") is None:
            add("Mesmo número de imagens no PDF do original e da cópia", False, "pdfimages indisponível: conferência inconclusiva")
        else:
            add("Mesmo número de imagens no PDF do original e da cópia", original["images"] == revised["images"],
                f"{original['images']} → {revised['images']}")
        add("Página e quebras: diferença de número de páginas registrada", True,
            f"{original.get('pages')} → {revised.get('pages')} páginas (mudança esperada quando margens e entrelinha mudam)")
    else:
        coverage = None
    return {
        "ok": all(c["ok"] for c in checks),
        "checks": checks,
        "pages": revised.get("pages"),
        "text_coverage": coverage,
        "network_isolated": bool(revised.get("network_isolated")),
    }
