"""Validasi input untuk endpoint produk."""

from .common import sebagai_desimal, sebagai_int


def validasi_produk(data):
    nama = str(data.get("nama_produk") or "").strip()
    if not nama or len(nama) > 150:
        return None, "nama_produk wajib diisi (maksimal 150 karakter)"

    deskripsi = data.get("deskripsi") or ""
    if not isinstance(deskripsi, str):
        return None, "deskripsi harus berupa teks"

    harga = sebagai_desimal(data.get("harga"))
    if harga is None or harga < 0:
        return None, "harga tidak valid"

    stok = sebagai_int(data.get("stok"))
    if stok is None or stok < 0:
        return None, "stok tidak valid"

    satuan = str(data.get("satuan") or "pcs").strip()
    if not satuan or len(satuan) > 20:
        return None, "satuan tidak valid"

    return {
        "nama_produk": nama,
        "deskripsi": deskripsi,
        "harga": str(harga),
        "stok": stok,
        "satuan": satuan,
    }, None
