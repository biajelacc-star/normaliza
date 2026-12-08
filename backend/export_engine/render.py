"""Renderização DOCX -> PDF com LibreOffice isolado, e conferência do PDF."""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def libreoffice_available() -> bool:
    return shutil.which("soffice") is not None


def render_pdf(docx_bytes: bytes, timeout: int = 180) -> dict:
    if not libreoffice_available():
        return {"ok": False, "error": "LibreOffice não está instalado no servidor."}
    with tempfile.TemporaryDirectory(prefix="normaliza_render_") as tmp:
        tmpdir = Path(tmp)
        src = tmpdir / "documento.docx"
        src.write_bytes(docx_bytes)
        profile = tmpdir / "lo_profile"
        cmd = [
            "soffice", f"-env:UserInstallation=file://{profile}", "--headless", "--norestore",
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
        text = ""
        if shutil.which("pdftotext"):
            text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
        page_texts = text.split("\f")
        if page_texts and not page_texts[-1].strip():
            page_texts = page_texts[:-1]
        return {"ok": True, "pdf_bytes": data, "pages": pages, "text": text, "page_texts": page_texts}


def text_coverage(doc_paragraph_texts: list[str], pdf_text: str) -> float:
    """Fração das palavras do documento (≥4 letras) que aparecem no PDF extraído."""
    norm = lambda s: re.findall(r"[A-Za-zÀ-ÿ]{4,}", s.lower())  # noqa: E731
    doc_words = [x for t in doc_paragraph_texts for x in norm(t)]
    if not doc_words:
        return 1.0
    pdf_words = set(norm(pdf_text))
    return round(sum(1 for x in doc_words if x in pdf_words) / len(doc_words), 4)
