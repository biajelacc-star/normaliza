"""Usuário confuso e descuidado, rodada de 2026-12-16.

Arquivo errado, documento em branco, só imagem, marco digitado sem
negrito, citação sem ano, referência copiada incompleta, senha colada
com espaço e mensagem técnica que assustava. O app tem que recusar
claro ou avisar curto, nunca aceitar calado nem prometer conformidade.
"""
import io

import pytest
from docx import Document
from docx.shared import Cm
from PIL import Image

from pipeline import analyze_bytes
from security.guest_auth import GuestConfig
from security.upload_validation import UploadRejected, validate_upload

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _save(doc) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (200, 120), (180, 120, 90)).save(buf, format="PNG")
    return buf.getvalue()


@pytest.mark.parametrize("make", [
    lambda: Document(),
    lambda: _doc_spaces(),
    lambda: _doc_image_only(),
])
def test_documento_sem_texto_recusado_claro(make):
    with pytest.raises(UploadRejected) as exc:
        analyze_bytes("errado.docx", _save(make()), content_type=DOCX)
    assert exc.value.code == "no_text"
    assert "Não encontrei texto" in exc.value.message


def _doc_spaces():
    doc = Document()
    doc.add_paragraph("   ")
    doc.add_paragraph("")
    return doc


def _doc_image_only():
    doc = Document()
    doc.add_picture(io.BytesIO(_png()), width=Cm(15))
    return doc


def test_mensagens_de_arquivo_errado_sem_jargao():
    for name, data, mime in [
        ("tcc.docx", b"%PDF-1.4", "application/pdf"),
        ("foto.docx", b"\x89PNG\r\n\x1a\nx", DOCX),
        ("tcc", b"x", DOCX),
    ]:
        with pytest.raises(UploadRejected) as exc:
            validate_upload(name, data, mime)
        msg = exc.value.message
        assert "ZIP" not in msg and "Content_Types" not in msg and "application/" not in msg
        assert ".docx" in msg


def test_senha_colada_com_espaco_entra():
    cfg = GuestConfig(enabled=True, password="senha-de-teste")
    assert cfg.check_password("  senha-de-teste ")
    assert not cfg.check_password("senha-errada")


def _doc_baguncado() -> bytes:
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin, sec.left_margin = Cm(3), Cm(3)
    sec.bottom_margin, sec.right_margin = Cm(2), Cm(2)
    doc.add_paragraph("UNIVERSIDADE FEDERAL DE MINAS GERAIS")
    doc.add_paragraph("MEU TCC COLADO DA INTERNET")
    doc.add_paragraph("RESUMO")  # caixa alta, sem negrito, sem estilo
    doc.add_paragraph("This abstract is in English and very short, without keywords.")
    doc.add_paragraph("SUMÁRIO")
    doc.add_paragraph("1 Introdução ........ 99")
    doc.add_paragraph("REFERÊNCIAS")
    doc.add_paragraph("1 INTRODUÇÃO")
    doc.add_paragraph(
        "Texto citando autor sem ano (Silva) e seguindo com palavras suficientes "
        "para o documento não ser curto demais nesta análise de teste aqui. " * 3)
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "A"
    table.cell(0, 1).text = "B"
    doc.add_paragraph("REFERÊNCIAS")
    doc.add_paragraph("SILVA, Ana. Artigo copiado. Disponível em: https://exemplo.invalid/x. Acesso em: ontem.")
    doc.add_paragraph("COSTA, Bruno. Livro sem ano nem editora copiado do Google.")
    return _save(doc)


def test_marco_sem_negrito_e_avisos_de_descuido():
    result = analyze_bytes("baguncado.docx", _doc_baguncado(), content_type=DOCX)
    findings = result["diagnosis"]["findings"]
    # RESUMO e SUMÁRIO digitados são identificados, não "não identificado"
    assert not any(f["rule_id"] == "UFMG-RES-001" and "não identificado" in f["detected_value"]
                   for f in findings)
    assert not any(f["rule_id"] == "UFMG-SUM-001" and "não identificado" in f["detected_value"]
                   for f in findings)
    # REFERÊNCIAS de verdade delimita a lista, a entrada do sumário não
    assert result["structure"]["landmarks"]["referencias"] is not None
    warnings = " ".join(result["meta"]["warnings"])
    assert "citação entre parênteses sem ano" in warnings
    assert "referência(s) sem ano" in warnings
    assert "Acesso em" in warnings
    assert "tabela(s)" in warnings


def test_documento_curto_avisa_arquivo_errado():
    doc = Document()
    doc.add_paragraph("Só um resuminho solto aqui.")
    result = analyze_bytes("curto.docx", _save(doc), content_type=DOCX)
    assert any("muito curto" in w for w in result["meta"]["warnings"])
