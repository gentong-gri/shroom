from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django import template

register = template.Library()


def _decimal_indonesia(value, *, max_decimals=None):
    if value is None or value == "":
        return ""
    try:
        number = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return value
    if not number.is_finite():
        return value
    if max_decimals is not None:
        number = number.quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    normalized = format(number, "f")
    integer, separator, fraction = normalized.partition(".")
    fraction = fraction.rstrip("0")
    sign = ""
    if integer.startswith(("-", "+")):
        sign, integer = integer[0], integer[1:]
    groups = []
    while integer:
        groups.append(integer[-3:])
        integer = integer[:-3]
    formatted_integer = ".".join(reversed(groups)) or "0"
    formatted = f"{sign}{formatted_integer}"
    return f"{formatted},{fraction}" if separator and fraction else formatted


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
    return _decimal_indonesia(value)


@register.filter(name="rupiah")
def rupiah(value):
    """Format nilai uang dalam Rupiah tanpa angka desimal."""
    formatted = _decimal_indonesia(value, max_decimals=0)
    if formatted == "":
        return "Rp 0"
    if not isinstance(formatted, str) or formatted.startswith(("Rp",)):
        return formatted
    try:
        Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return formatted
    return f"Rp {formatted}"
