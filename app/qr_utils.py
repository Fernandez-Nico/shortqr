import base64
from io import BytesIO
import qrcode


def build_qr_bytes(data: str) -> bytes:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def build_qr_base64(data: str) -> str:
    raw = build_qr_bytes(data)
    return base64.b64encode(raw).decode("ascii")