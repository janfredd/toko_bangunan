"""Validasi input untuk endpoint pesanan."""

from .common import sebagai_int

ORDER_STATUSES = (
    "Menunggu Pembayaran",
    "Diproses",
    "Dikirim",
    "Selesai",
    "Dibatalkan",
)


def validasi_items(items):
    if not isinstance(items, list) or not items:
        return None, "items wajib diisi dan tidak boleh kosong"
    if len(items) > 100:
        return None, "items terlalu banyak"

    bersih = []
    for item in items:
        if not isinstance(item, dict):
            return None, "setiap item harus berupa objek"
        product_id = sebagai_int(item.get("product_id"))
        jumlah = sebagai_int(item.get("jumlah"))
        if product_id is None or product_id <= 0:
            return None, "product_id tidak valid"
        if jumlah is None or jumlah <= 0:
            return None, "jumlah harus lebih dari 0"
        bersih.append({"product_id": product_id, "jumlah": jumlah})
    return bersih, None
