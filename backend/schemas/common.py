"""Helper konversi tipe yang dipakai lintas schema."""

from decimal import Decimal, InvalidOperation


def sebagai_int(nilai):
    if isinstance(nilai, bool):
        return None
    try:
        return int(nilai)
    except (TypeError, ValueError):
        return None


def sebagai_desimal(nilai):
    if isinstance(nilai, bool):
        return None
    try:
        angka = Decimal(str(nilai))
    except (InvalidOperation, TypeError, ValueError):
        return None
    if not angka.is_finite():
        return None
    return angka
