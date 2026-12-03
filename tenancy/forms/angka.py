"""Field angka Indonesia reusable untuk formulir tenancy."""

from decimal import Decimal

from django import forms
from core.angka import format_angka
from django.core.exceptions import ValidationError

from core.angka import parse_angka


class AngkaInput(forms.TextInput):
    """Widget input angka yang dikelola formatter global server dan JavaScript."""

    def __init__(self, attrs=None, *, preset="rupiah"):
        self.preset = preset
        attrs = {"type": "text", "inputmode": "decimal", "autocomplete": "off", **(attrs or {})}
        attrs.setdefault("data-angka", preset)
        super().__init__(attrs)

    def format_value(self, value):
        if isinstance(value, (Decimal, int)) and not isinstance(value, bool):
            # Rupiah tidak memakai desimal; hanya takaran yang butuh presisi
            # pecahan. Preset lain memakai 4 desimal agar nilai satuan tetap akurat.
            decimals = {"int": 0, "rupiah": 0, "selisih": 0, "takaran": 6}.get(self.preset, 4)
            return format_angka(value, desimal=decimals)
        return super().format_value(value)


class AngkaIntegerField(forms.IntegerField):
    """Integer field berbasis parser angka global untuk jumlah unit."""

    default_error_messages = {
        **forms.IntegerField.default_error_messages,
        "invalid": "Masukkan bilangan bulat yang valid.",
    }

    def to_python(self, value):
        if value in self.empty_values:
            return None
        try:
            parsed = parse_angka(value)
        except ValueError as error:
            raise ValidationError(str(error), code="invalid") from error
        if parsed != parsed.to_integral_value():
            raise ValidationError("Masukkan bilangan bulat tanpa desimal.", code="invalid")
        return super().to_python(int(parsed))


class AngkaDecimalField(forms.DecimalField):
    """DecimalField yang menerima format Indonesia atau desimal bertitik."""

    default_error_messages = {
        **forms.DecimalField.default_error_messages,
        "invalid": "Format angka tidak valid. Contoh: 1.234,5, 0.5, atau 0,5",
    }

    def to_python(self, value):
        if value in self.empty_values:
            return None
        try:
            parsed = parse_angka(value)
        except ValueError as error:
            raise ValidationError(str(error), code="invalid") from error
        return super().to_python(parsed)
