"""Validação de upload antes de qualquer processamento.

Nada aqui executa macros, carrega conteúdo externo ou envia o arquivo a
serviços de terceiros.
"""
from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass

MAX_UPLOAD_BYTES = 30 * 1024 * 1024          # 30 MB enviados
MAX_UNCOMPRESSED_BYTES = 300 * 1024 * 1024   # 300 MB descompactados
MAX_COMPRESSION_RATIO = 200                  # por entrada
RATIO_CHECK_MIN_BYTES = 1 * 1024 * 1024      # taxa só é avaliada acima de 1 MB descompactado
MAX_ENTRY_BYTES = 100 * 1024 * 1024          # por entrada descompactada
MAX_XML_PART_BYTES = 60 * 1024 * 1024        # por parte XML (document.xml etc.)
MAX_ENTRIES = 5000

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
ACCEPTED_MIMES = {DOCX_MIME, "application/octet-stream", "application/zip", ""}
OLE_MAGIC = bytes.fromhex("D0CF11E0A1B11AE1")
REQUIRED_PARTS = ("[Content_Types].xml", "word/document.xml")


class UploadRejected(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message

    def __reduce__(self):  # atravessa o processo isolado (security/limits.py)
        return (type(self), (self.code, self.message))


@dataclass
class UploadInfo:
    filename: str
    size_bytes: int
    entries: int
    uncompressed_bytes: int
    has_macros: bool
    has_comments: bool
    has_tracked_changes_part: bool
    warnings: list[str]


def validate_upload(filename: str, data: bytes, content_type: str | None = None) -> UploadInfo:
    warnings: list[str] = []
    name = (filename or "").strip()
    lower = name.lower()

    if not lower.endswith(".docx"):
        if lower.endswith((".doc", ".docm", ".odt", ".pdf", ".rtf")):
            raise UploadRejected(
                "unsupported_format",
                "Nesta versão o NORMALIZA aceita apenas .docx. Abra o arquivo no Word ou LibreOffice e salve como .docx.",
            )
        raise UploadRejected("bad_extension", "Esse arquivo não termina em .docx. Confira se enviou o arquivo certo e salve o trabalho como .docx no Word ou LibreOffice.")

    if content_type and content_type.split(";")[0].strip() not in ACCEPTED_MIMES:
        raise UploadRejected("bad_mime", "Esse arquivo não parece um documento Word .docx, mesmo com esse nome. Confira se enviou o arquivo certo e salve o trabalho como .docx no Word ou LibreOffice.")

    if len(data) == 0:
        raise UploadRejected("empty", "O arquivo está vazio, sem nada dentro. Confira se enviou o arquivo certo.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise UploadRejected("too_large", f"O arquivo tem {len(data) / 1024 / 1024:.1f} MB e o limite é 30 MB. Comprima as imagens do documento e tente de novo.")

    if data[:8] == OLE_MAGIC:
        raise UploadRejected(
            "protected_or_legacy",
            "O arquivo está protegido por senha (criptografado) ou é um .doc antigo renomeado. Remova a senha e salve novamente como .docx.",
        )
    if data[:2] != b"PK":
        raise UploadRejected("not_zip", "Esse arquivo não é um documento Word .docx de verdade, mesmo com esse nome. Pode ser PDF ou imagem renomeada. Salve o trabalho como .docx no Word ou LibreOffice.")

    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise UploadRejected("corrupted", "Não consegui abrir esse arquivo, ele pode estar corrompido ou incompleto. Abra no Word, salve uma cópia como .docx e envie a cópia.")

    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_ENTRIES:
            raise UploadRejected("too_many_entries", "O pacote tem entradas demais para um documento.")
        total = 0
        names = set()
        for info in infos:
            if info.filename.startswith("/") or ".." in info.filename.split("/") or "\\" in info.filename:
                raise UploadRejected("unsafe_path", "O pacote contém caminhos inválidos.")
            if info.filename.lower() in {n.lower() for n in names}:
                raise UploadRejected("duplicate_part", "O pacote contém partes com nome repetido; o arquivo foi recusado por segurança.")
            if info.file_size > MAX_ENTRY_BYTES:
                raise UploadRejected("entry_too_large", "Uma parte do pacote é grande demais para um documento; o arquivo foi recusado por segurança.")
            if info.filename.lower().endswith((".xml", ".rels")) and info.file_size > MAX_XML_PART_BYTES:
                raise UploadRejected("xml_too_large", "Uma parte XML do pacote é grande demais; o arquivo foi recusado por segurança.")
            if info.flag_bits & 0x1:
                raise UploadRejected("encrypted_zip", "O pacote ZIP está criptografado.")
            total += info.file_size
            names.add(info.filename)
            if info.file_size > RATIO_CHECK_MIN_BYTES and info.file_size / max(info.compress_size, 1) > MAX_COMPRESSION_RATIO:
                raise UploadRejected("zip_bomb", "Taxa de compressão anômala; o arquivo foi recusado por segurança.")
        if total > MAX_UNCOMPRESSED_BYTES:
            raise UploadRejected("zip_bomb", "Conteúdo descompactado grande demais; o arquivo foi recusado por segurança.")

        for part in REQUIRED_PARTS:
            if part not in names:
                raise UploadRejected("not_docx", "Esse arquivo não é um documento Word .docx de verdade. Confira se enviou o arquivo certo e salve o trabalho como .docx.")

        ctypes = zf.read("[Content_Types].xml")
        if b"macroEnabled" in ctypes:
            raise UploadRejected("macro_enabled", "Documento com macros (.docm) não é aceito.")
        # DTD em qualquer parte XML ou de relações, em UTF-8 ou UTF-16, mesmo
        # depois de comentário longo: varre a parte inteira, não só o começo.
        for info in infos:
            if not info.filename.lower().endswith((".xml", ".rels")):
                continue
            raw = zf.read(info.filename)
            for enc in ("utf-8", "utf-16-le", "utf-16-be"):
                try:
                    text = raw.decode(enc, errors="ignore").upper()
                except Exception:
                    continue
                if "<!DOCTYPE" in text:
                    raise UploadRejected("dtd", "Pacote com DTD não é aceito.")
        try:
            zf.testzip()
        except Exception:
            raise UploadRejected("corrupted", "Não consegui abrir esse arquivo inteiro, ele pode estar corrompido. Abra no Word, salve uma cópia como .docx e envie a cópia.")

        has_macros = any(n.lower().endswith("vbaproject.bin") for n in names)
        if has_macros:
            warnings.append("O pacote contém um projeto de macros; ele será preservado, mas nunca executado.")
        has_comments = "word/comments.xml" in names
        if has_comments:
            warnings.append("O documento tem comentários; eles são preservados.")
        doc_xml = zf.read("word/document.xml")
        has_tracked = b"<w:ins " in doc_xml or b"<w:del " in doc_xml
        if has_tracked:
            warnings.append("O documento tem alterações controladas pendentes; o texto é avaliado como está, sem aceitar ou rejeitar marcas.")

    return UploadInfo(
        filename=name,
        size_bytes=len(data),
        entries=len(infos),
        uncompressed_bytes=total,
        has_macros=has_macros,
        has_comments=has_comments,
        has_tracked_changes_part=has_tracked,
        warnings=warnings,
    )
