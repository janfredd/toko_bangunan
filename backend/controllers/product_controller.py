"""Controller untuk operasi produk."""

import re

from db import call_procedure
from schemas.product_schema import validasi_produk

from .common import body, catat_audit, hasil_sukses, response, status_dari_pesan


def list_products():
    results, _ = call_procedure('sp_get_all_produk', [])
    return response(data=results)


def get_product(product_id):
    results, _ = call_procedure('sp_get_produk_by_id', [product_id])
    data = next(iter(results), None)
    if data is None:
        return response(message="Produk tidak ditemukan", status=404)
    return response(data=data)


def add_product():
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    data, error = validasi_produk(d)
    if error:
        return response(message=error, status=400)

    _, out = call_procedure('sp_tambah_produk', [
        data["nama_produk"],
        data["deskripsi"],
        data["harga"],
        data["stok"],
        data["satuan"],
    ], out_count=1)

    status = status_dari_pesan(out[0], sukses=201)
    product_id = None
    if hasil_sukses(out[0]):
        match = re.search(r"id=(\d+)", out[0])
        product_id = int(match.group(1)) if match else None
        if product_id:
            catat_audit("products", "INSERT", product_id, data_baru=data)
    return response(message=out[0], status=status)


def update_product(product_id):
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    data, error = validasi_produk(d)
    if error:
        return response(message=error, status=400)

    _, out = call_procedure('sp_update_produk', [
        product_id,
        data["nama_produk"],
        data["deskripsi"],
        data["harga"],
        data["stok"],
        data["satuan"],
    ], out_count=1)

    status = status_dari_pesan(out[0], sukses=200)
    if status == 200:
        catat_audit("products", "UPDATE", product_id, data_baru=data)
    return response(message=out[0], status=status)


def delete_product(product_id):
    _, out = call_procedure('sp_hapus_produk', [product_id], out_count=1)
    status = status_dari_pesan(out[0], sukses=200)
    if status == 200:
        catat_audit("products", "DELETE", product_id,
                    data_baru={"id": product_id})
    return response(message=out[0], status=status)
