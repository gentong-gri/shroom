"""Parser angka Indonesia bersama. Modul ini sengaja tidak bergantung pada Django."""

import re
from decimal import Decimal, InvalidOperation


_FORMAT_ERROR = "Format angka tidak valid. Contoh: 1.234,5, 0,5, atau 1.234"
# Format Indonesia dengan koma desimal: 1.234,56 atau 1234,56 atau ,56
# Juga menerima .56 (titik desimal tanpa nol depan) sebagai kenyamanan
_GROUPED_INDONESIAN = re.compile(r"^-?(?:(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?|[,.]\d+)$")
# Hanya ribuan dengan titik (kelompok tepat 3 digit): 1.234 atau 1.234.567
_GROUPED_DOTS_ONLY = re.compile(r"^-?\d{1,3}(?:\.\d{3})+$")
# Integer saja: 1234 atau -1234
_INTEGER_ONLY = re.compile(r"^-?\d+$")
# Desimal dengan titik HANYA jika awalan nol: 0.500 atau 0.5
_ZERO_LEADING_DOT_DECIMAL = re.compile(r"^0\.\d+$")


# Desimal dengan titik tanpa nol depan: .5, .500, -.5 (kenyamanan, sama seperti ,5)
_DOT_DECIMAL_NO_LEADING_ZERO = re.compile(r"^-?\.\d+$")


def parse_angka(teks: str | None) -> Decimal | None:
    """Parse angka Indonesia ketat.

    Aturan:
    - Koma (,) HANYA untuk pemisah desimal. Format: 1.234,56 atau 1234,56 atau ,56
    - Titik (.) HANYA untuk pemisah ribuan dengan kelompok TENAT 3 digit: 1.234, 1.234.567
    - Titik tunggal sebagai desimal HANYA diperbolehkan jika awalan nol: 0.5, 0.500
    - Titik desimal tanpa nol depan (.5) DIPERBOLEHKAN sebagai kenyamanan (sama seperti ,5)
    - Format ambigu (12.5, 1234.5, 1.23.456, 1,234.5) DITOLAK
    """
    if teks is None or teks == "":
        return None
    if not isinstance(teks, str):
        raise ValueError(_FORMAT_ERROR)
    value = teks.strip()
    if not value:
        return None

    # Kasus dengan koma -> format Indonesia standar (koma = desimal, titik = ribuan)
    if "," in value:
        if not _GROUPED_INDONESIAN.fullmatch(value):
            raise ValueError(_FORMAT_ERROR)
        # Hilangkan titik ribuan, ganti koma jadi titik untuk Decimal
        canonical = value.replace(".", "").replace(",", ".")
        return _to_decimal(canonical)

    # Kasus tanpa koma
    # 1. Desimal dengan titik HANYA jika awalan nol: 0.5, 0.500, -0.5
    #    Harus dicek SEBELUM grouped dots karena 0.500 juga match grouped dots regex
    if _ZERO_LEADING_DOT_DECIMAL.fullmatch(value.lstrip("-")):
        return _to_decimal(value)

    # 1b. Desimal dengan titik tanpa nol depan: .5, .500, -.5 (kenyamanan)
    # Decimal() sudah bisa parse -.5 langsung, tidak perlu tambah "0"
    if _DOT_DECIMAL_NO_LEADING_ZERO.fullmatch(value):
        return _to_decimal(value)

    # 2. Hanya ribuan dengan titik (kelompok 3 digit): 1.234, 1.234.567
    #    Integer part tidak boleh "0" (0.500 sudah ditangani di atas)
    if _GROUPED_DOTS_ONLY.fullmatch(value):
        unsigned = value.lstrip("-")
        integer_part = unsigned.split(".")[0]
        if integer_part == "0":
            # 0.500 sudah ditangani di atas, ini tidak seharusnya terjadi tapi safety
            raise ValueError(_FORMAT_ERROR)
        # Hilangkan semua titik
        canonical = value.replace(".", "")
        return _to_decimal(canonical)

    # 3. Integer saja: 1234, -1234
    if _INTEGER_ONLY.fullmatch(value):
        return _to_decimal(value)

    # Semua format lain DITOLAK (termasuk 12.5, 1234.5, 1.23.456, 1,234.5, dll)
    raise ValueError(_FORMAT_ERROR)


def _to_decimal(canonical: str) -> Decimal:
    try:
        return Decimal(canonical)
    except InvalidOperation as error:
        raise ValueError(_FORMAT_ERROR) from error


def format_angka(nilai, desimal: int | None = None) -> str:
    """Format Decimal menjadi tampilan Indonesia, opsional membatasi desimal.

    Output: titik untuk ribuan, koma untuk desimal.
    Contoh: 1234567.89 → "1.234.567,89"
    """
    if nilai is None or nilai == "":
        return ""
    number = nilai if isinstance(nilai, Decimal) else Decimal(str(nilai))
    if not number.is_finite():
        raise ValueError("Nilai angka harus terbatas.")

    # Jangan tampilkan "-0" untuk nilai nol negatif (mis. selisih pembulatan).
    if number.is_zero():
        number = abs(number)

    # Proper rounding for display if desimal specified
    if desimal is not None:
        from decimal import ROUND_HALF_UP
        quantize_exp = Decimal("0.1") ** desimal
        number = number.quantize(quantize_exp, rounding=ROUND_HALF_UP)
    
    normalized = format(number, "f")
    integer, _, fraction = normalized.partition(".")
    fraction = fraction.rstrip("0")
    sign = ""
    if integer.startswith("-"):
        sign, integer = "-", integer[1:]
    groups = []
    while integer:
        groups.append(integer[-3:])
        integer = integer[:-3]
    formatted = f"{sign}{'.'.join(reversed(groups)) or '0'}"
    return f"{formatted},{fraction}" if fraction else formatted