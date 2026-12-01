"""Pembuatan QR code rak untuk URL detail rak yang stabil."""
import base64
from io import BytesIO

import qrcode


def rack_qr_data_uri(url):
    """Kembalikan QR PNG sebagai data URI agar siap ditampilkan atau dicetak."""
    image = qrcode.make(url, box_size=8, border=3)
    output = BytesIO()
    image.save(output, format="PNG")
    encoded = base64.b64encode(output.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"
