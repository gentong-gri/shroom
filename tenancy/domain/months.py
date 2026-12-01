"""Helper periode bulanan yang dipakai laporan dan overhead."""

from datetime import date

from django.utils import timezone

MONTH_NAMES = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)


def parse_month(value, *, today=None):
    """Kembalikan awal bulan dari string YYYY-MM; default bulan berjalan."""
    today = today or timezone.localdate()
    if value:
        try:
            year, month = (int(part) for part in value.split("-", 1))
            return date(year, month, 1)
        except (TypeError, ValueError):
            pass
    return today.replace(day=1)


def shift_month(month_start, offset):
    index = month_start.year * 12 + month_start.month - 1 + offset
    year, month = divmod(index, 12)
    return date(year, month + 1, 1)


def month_value(month_start):
    return f"{month_start.year:04d}-{month_start.month:02d}"


def month_label(month_start):
    return f"{MONTH_NAMES[month_start.month - 1]} {month_start.year}"
