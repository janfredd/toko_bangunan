"""Validasi dan parsing input untuk endpoint laporan."""

from datetime import datetime

from .common import sebagai_int


def rentang_tanggal_valid(start, end):
    if not start or not end:
        return False
    try:
        mulai = datetime.strptime(start, "%Y-%m-%d").date()
        selesai = datetime.strptime(end, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return False
    return mulai <= selesai


def parse_limit(nilai, default=5, minimum=1, maksimum=50):
    limit = sebagai_int(nilai)
    if limit is None:
        limit = default
    return max(minimum, min(limit, maksimum))
