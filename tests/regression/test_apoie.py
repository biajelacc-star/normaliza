"""Seção Apoie o NORMALIZA (Pix estático): chave exata, nenhuma integração
financeira, nenhum formulário, QR Code usado sem alteração e contraste legível."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FRONT = ROOT / "frontend"
PIX_KEY = "f43e3f62-ad8e-4a06-a1d4-b1bae5a37d5c"  # cópia independente da chave informada por Bianca
QR = FRONT / "public" / "apoie" / "qr_pix_normaliza.png"
# Arquivo e payload fornecidos por Bianca em 08/12/2026: o QR usado tem de ser exatamente esse.
QR_SHA256 = "dd4bd8c1a8a3eadf"  # início do SHA-256 do PNG fornecido
QR_PAYLOAD = ("00020101021126580014br.gov.bcb.pix0136f43e3f62-ad8e-4a06-a1d4-b1bae5a37d5c5204000053039865802BR"
              "5922BIANCA JESSICA L CUNHA6014BELO HORIZONTE62070503***63041FA4")
APOIE_FILES = [FRONT / "src/app/comunidade/apoie/page.tsx", FRONT / "src/components/CopyPixKey.tsx", FRONT / "src/lib/apoie.ts"]


def test_pix_key_is_exact_and_defined_in_one_place():
    src = (FRONT / "src/lib/apoie.ts").read_text(encoding="utf-8")
    assert f'export const PIX_KEY = "{PIX_KEY}";' in src
    hits = [p for p in list((FRONT / "src").rglob("*.ts*")) + list((ROOT / "backend").rglob("*.py"))
            if PIX_KEY in p.read_text(encoding="utf-8")]
    assert hits == [FRONT / "src/lib/apoie.ts"]


def test_no_payment_integration_dependencies_or_routes():
    deps = json.loads((FRONT / "package.json").read_text(encoding="utf-8"))
    names = " ".join(list(deps.get("dependencies", {})) + list(deps.get("devDependencies", {}))).lower()
    reqs = (ROOT / "backend/requirements.txt").read_text(encoding="utf-8").lower()
    for bad in ("stripe", "mercadopago", "mercado-pago", "pagseguro", "paypal", "pagarme", "asaas", "gerencianet",
                "efi", "pix-", "qrcode"):
        assert bad not in names and bad not in reqs, bad
    api = (ROOT / "backend/api/main.py").read_text(encoding="utf-8").lower()
    assert not re.search(r"@app\.\w+\(\"/api/[^\"]*(pix|doac|pagamento|donat|payment)", api)


def test_apoie_has_no_form_no_network_and_no_generated_qr():
    for f in APOIE_FILES:
        src = f.read_text(encoding="utf-8")
        assert "<form" not in src and "<input" not in src and "<textarea" not in src, f.name
        assert "fetch(" not in src and "XMLHttpRequest" not in src and "localStorage" not in src, f.name
        assert "qrcode" not in src.lower(), f.name  # nenhum QR gerado por código


def test_page_text_is_the_one_defined_by_bianca():
    src = (FRONT / "src/app/comunidade/apoie/page.tsx").read_text(encoding="utf-8")
    for line in [
        "Apoie o NORMALIZA",
        "O NORMALIZA é um projeto independente dedicado a tornar a normalização acadêmica mais acessível, clara e confiável.",
        "Se a plataforma contribuiu com seu trabalho ou se você acredita na importância desse projeto, considere fazer uma contribuição voluntária.",
        "Sua ajuda contribui para a manutenção da plataforma, melhorias contínuas, infraestrutura e desenvolvimento de novas funcionalidades.",
        "Toda contribuição é espontânea e faz diferença.",
        "O acesso às funcionalidades não depende de doações.",
    ]:
        assert line in src, line


def _lum(hex_color):
    c = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def _ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_colors_used_on_the_page_meet_wcag_aa():
    css = (FRONT / "src/app/globals.css").read_text(encoding="utf-8")
    tok = dict(re.findall(r"--([a-z-]+):\s*(#[0-9a-fA-F]{6});", css))
    pairs = [("ink", "paper"), ("ink", "surface"), ("muted", "surface"), ("muted", "paper"), ("accent", "surface")]
    for fg, bg in pairs:
        assert _ratio(tok[fg], tok[bg]) >= 4.5, (fg, bg, round(_ratio(tok[fg], tok[bg]), 2))


def _tlv(payload: str) -> dict:
    """Campos de primeiro nível do payload EMV do Pix (id de 2 dígitos, tamanho de 2, valor)."""
    out, i = {}, 0
    while i + 4 <= len(payload):
        tag, size = payload[i:i + 2], int(payload[i + 2:i + 4])
        out[tag] = payload[i + 4:i + 4 + size]
        i += 4 + size
    return out


def test_tlv_parser_reads_value_field():
    assert _tlv("000201" + "5403" + "1.0")["54"] == "1.0"


@pytest.mark.skipif(not QR.exists(), reason="qr_pix_normaliza.png ainda não foi fornecido; a página mostra aviso no lugar")
def test_qr_image_is_a_readable_static_pix_with_the_exact_key():
    cv2 = pytest.importorskip("cv2")
    data = QR.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    img = cv2.imread(str(QR))
    h, w = img.shape[:2]
    assert abs(h - w) <= 2 and min(h, w) >= 250  # quadrado e grande o bastante para câmeras
    payload, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    assert payload.startswith("000201") and "BR.GOV.BCB.PIX" in payload.upper()
    assert PIX_KEY in payload and "BIANCA JESSICA L CUNHA" in payload
    fields = _tlv(payload)
    assert "54" not in fields  # Pix estático sem valor definido: o campo 54 (valor) não existe
    assert fields["01"] == "11"  # 11 = estático
    assert PIX_KEY in fields["26"]
    assert payload == QR_PAYLOAD
    assert _crc16(payload[:-4]) == payload[-4:]


def test_qr_file_is_exactly_the_one_provided():
    import hashlib
    assert QR.exists(), "qr_pix_normaliza.png ausente"
    assert hashlib.sha256(QR.read_bytes()).hexdigest().startswith(QR_SHA256)


def _crc16(s: str) -> str:
    """CRC16-CCITT (0xFFFF) usado no payload do Pix."""
    crc = 0xFFFF
    for b in s.encode():
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else crc << 1
            crc &= 0xFFFF
    return f"{crc:04X}"
