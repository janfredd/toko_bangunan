"""Controller untuk operasi pesanan."""

import json

from db import call_procedure
from security import current_user
from schemas.order_schema import ORDER_STATUSES, validasi_items

from .common import (
    ambil_pesanan,
    body,
    catat_audit,
    hasil_sukses,
    response,
    status_dari_pesan,
)


def create_order():
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    items, error = validasi_items(d.get('items'))
    if error:
        return response(message=error, status=400)

    # Pastikan produk ada & aktif sebelum transaksi (memberi 404 yang jelas).
    for item in items:
        results, _ = call_procedure(
            'sp_get_produk_by_id', [item["product_id"]]
        )
        if not results:
            return response(
                message="Produk tidak ditemukan atau tidak aktif", status=404
            )

    # Identitas selalu dari token. user_id di body diabaikan.
    user_id = current_user()["id"]
    items_json = json.dumps(items)

    _, out = call_procedure('sp_buat_pesanan', [user_id, items_json], out_count=2)

    if not hasil_sukses(out[1]):
        return response(message=out[1], status=status_dari_pesan(out[1], sukses=201))

    return response(
        data={"order_id": out[0]},
        message=out[1],
        status=201
    )


def cancel_order(order_id):
    pesanan = ambil_pesanan(order_id)
    if pesanan is None:
        return response(message="Pesanan tidak ditemukan", status=404)

    user = current_user()
    if user["role"] != "pemilik" and pesanan["user_id"] != user["id"]:
        # 404 supaya customer tidak bisa menebak pesanan milik orang lain.
        return response(message="Pesanan tidak ditemukan", status=404)

    _, out = call_procedure('sp_batalkan_pesanan', [order_id], out_count=1)
    status = status_dari_pesan(out[0], sukses=200)
    if status == 200:
        catat_audit("orders", "UPDATE", order_id,
                    data_baru={"id": order_id, "status_pesanan": "Dibatalkan"})
    return response(message=out[0], status=status)


def update_status(order_id):
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    status_baru = d.get('status')
    if status_baru not in ORDER_STATUSES:
        return response(message="Status tidak valid", status=400)

    pesanan = ambil_pesanan(order_id)
    if pesanan is None:
        return response(message="Pesanan tidak ditemukan", status=404)
    if pesanan["status_pesanan"] == "Dibatalkan":
        return response(message="Pesanan yang dibatalkan tidak bisa diubah", status=400)

    _, out = call_procedure('sp_update_status_pesanan', [
        order_id, status_baru
    ], out_count=1)
    status = status_dari_pesan(out[0], sukses=200)
    if status == 200:
        catat_audit("orders", "UPDATE", order_id,
                    data_lama={"status_pesanan": pesanan["status_pesanan"]},
                    data_baru={"status_pesanan": status_baru})
    return response(message=out[0], status=status)


def user_orders(user_id):
    user = current_user()
    if user["role"] != "pemilik" and user["id"] != user_id:
        return response(message="Akses ditolak", status=403)

    users, _ = call_procedure('sp_get_user_by_id', [user_id])
    if not users:
        return response(message="User tidak ditemukan", status=404)

    results, _ = call_procedure('sp_get_pesanan_user', [user_id])
    return response(data=results)


def all_orders():
    results, _ = call_procedure('sp_get_semua_pesanan', [])
    return response(data=results)


def order_detail(order_id):
    pesanan = ambil_pesanan(order_id)
    if pesanan is None:
        return response(message="Pesanan tidak ditemukan", status=404)

    user = current_user()
    if user["role"] != "pemilik" and pesanan["user_id"] != user["id"]:
        return response(message="Pesanan tidak ditemukan", status=404)

    results, _ = call_procedure('sp_get_detail_pesanan', [order_id])
    return response(data=results)
