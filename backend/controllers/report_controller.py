"""Controller untuk laporan penjualan dan audit log."""

from flask import request

from db import call_procedure
from schemas.report_schema import parse_limit, rentang_tanggal_valid

from .common import response


def get_audit_logs():
    results, _ = call_procedure('sp_get_audit_logs', [])
    return response(data=results)


def sales_report():
    start = request.args.get('start')
    end = request.args.get('end')
    if not rentang_tanggal_valid(start, end):
        return response(message="Rentang tanggal tidak valid", status=400)
    results, out = call_procedure(
        'sp_get_laporan_penjualan_harian', [start, end], out_count=2
    )
    return response(data=results, message=out[1], status=out[0])


def total_sales():
    start = request.args.get('start')
    end = request.args.get('end')
    if not rentang_tanggal_valid(start, end):
        return response(message="Rentang tanggal tidak valid", status=400)
    results, out = call_procedure(
        'sp_get_total_penjualan', [start, end], out_count=2
    )
    return response(data=next(iter(results), None), message=out[1], status=out[0])


def top_products():
    limit = parse_limit(request.args.get('limit', 5))
    results, _ = call_procedure('sp_get_produk_terlaris', [limit])
    return response(data=results)
