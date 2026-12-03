"""Filter tampilan angka berbasis formatter global di ``core.angka``."""

from decimal import Decimal, InvalidOperation

from django import template

from core.angka import format_angka

register = template.Library()


def _format_nilai(value, *, max_decimals=None):
    """Format angka memakai satu sumber kebenaran di ``core.angka``.

    Nilai yang bukan angka (mis. teks bebas) dikembalikan apa adanya agar
    filter tetap aman dipakai di template campuran.
    """
    if value is None or value == "":
        return ""
    try:
        number = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return value
    if not number.is_finite():
        return value
    return format_angka(number, desimal=max_decimals)


@register.filter
def get_item(mapping, key):
    """Ambil item mapping dengan key yang dibuat dinamis di template."""
    return mapping.get(key, "") if hasattr(mapping, "get") else ""


@register.filter
def form_field(form, name):
    """Ambil BoundField memakai nama yang dirangkai dari data template."""
    return form[name] if name in form.fields else ""


@register.filter
def angka_ringkas(value):
    """Format angka Indonesia dengan pemisah ribuan dan desimal ringkas."""
    return _format_nilai(value)


@register.filter(name="rupiah")
def rupiah(value):
    """Format nilai uang dalam Rupiah tanpa angka desimal."""
    formatted = _format_nilai(value, max_decimals=0)
    if formatted == "":
        return "Rp 0"
    if not isinstance(formatted, str) or formatted.startswith(("Rp",)):
        return formatted
    try:
        Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return formatted
    return f"Rp {formatted}"
