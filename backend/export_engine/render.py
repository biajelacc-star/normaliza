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
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

MIN_TEXT_COVERAGE = 0.95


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


def render_pdf(docx_bytes: bytes, timeout: int = 180) -> dict:
    if not libreoffice_available():
        return {"ok": False, "error": "LibreOffice não está instalado no servidor."}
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
            subprocess.run(cmd, capture_output=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "Tempo de renderização esgotado."}
        pdf = tmpdir / "documento.pdf"
        if not pdf.exists():
            return {"ok": False, "error": "O LibreOffice não gerou o PDF."}
        data = pdf.read_bytes()
        pages = None
        if shutil.which("pdfinfo"):
            info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
            m = re.search(r"Pages:\s+(\d+)", info)
            pages = int(m.group(1)) if m else None
        text = None
        if shutil.which("pdftotext"):
            text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
        images = None
        if shutil.which("pdfimages"):
            listing = subprocess.run(["pdfimages", "-list", str(pdf)], capture_output=True, text=True).stdout
            images = max(len([ln for ln in listing.splitlines() if ln.strip()]) - 2, 0)
        return {
            "ok": True, "pdf_bytes": data, "pages": pages, "text": text, "images": images,
            "network_isolated": bool(prefix),
        }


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
