import json
import os
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

import mysql.connector
from dotenv import load_dotenv
from flask import Flask, jsonify, request

from db import call_procedure, execute_query, fetch_one, insert_audit_log
from security import (
    create_access_token, 
    current_user,
    hash_password,
    password_needs_rehash,
    role_required,
    token_required,
    verify_password,
)

load_dotenv()

app = Flask(__name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 8
ORDER_STATUSES = (
    "Menunggu Pembayaran",
    "Diproses",
    "Dikirim",
    "Selesai",
    "Dibatalkan",
)



def response(data=None, message="OK", status=200):
    return jsonify({
        "status": status,
        "message": message,
        "data": data
    }), status


def body():
    data = request.get_json(silent=True)
    if isinstance(data, dict):
        return data
    return None


def hasil_sukses(teks):
    return str(teks).upper().startswith("SUKSES")


def status_dari_pesan(pesan, sukses=200):
    if hasil_sukses(pesan):
        return sukses
    if "tidak ditemukan" in str(pesan).lower():
        return 404
    return 400


def validasi_email(email):
    return bool(email) and len(email) <= 100 and bool(EMAIL_RE.match(email))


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


def catat_audit(nama_tabel, aksi, record_id, data_lama=None, data_baru=None,
                diubah_oleh=None):
    """Audit log tidak boleh menggagalkan operasi utama."""
    if diubah_oleh is None:
        user = current_user()
        diubah_oleh = user["email"] if user else "system"
    try:
        insert_audit_log(
            nama_tabel=nama_tabel,
            aksi=aksi,
            record_id=record_id,
            data_lama=data_lama,
            data_baru=data_baru,
            diubah_oleh=diubah_oleh,
        )
    except mysql.connector.Error:
        app.logger.warning("Audit log gagal ditulis untuk %s#%s", nama_tabel, record_id)


def ambil_pesanan(order_id):
    return fetch_one(
        "SELECT id, user_id, status_pesanan FROM orders WHERE id = %s",
        (order_id,),
    )


def profil_publik(user):
    return {
        "id": user["id"],
        "nama_lengkap": user["nama_lengkap"],
        "email": user["email"],
        "role": user["role"],
        "no_telepon": user.get("no_telepon"),
        "alamat": user.get("alamat"),
    }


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


# =========================================
# HEALTH
# =========================================
@app.route('/api', methods=['GET'])
def index():
    return response(message="API toko bangunan")


@app.route('/api/health', methods=['GET'])
def health():
    return response(message="API toko bangunan berjalan")


# =========================================
# AUTH
# =========================================
@app.route('/api/auth/register', methods=['POST'])
def register():
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    nama = str(d.get('nama_lengkap') or '').strip()
    email = str(d.get('email') or '').strip().lower()
    password = d.get('password') or ''
    no_telepon = str(d.get('no_telepon') or '').strip()
    alamat = str(d.get('alamat') or '').strip()

    if not nama or len(nama) > 100:
        return response(message="nama_lengkap wajib diisi (maksimal 100 karakter)", status=400)
    if not validasi_email(email):
        return response(message="Email tidak valid", status=400)
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        return response(
            message="Password minimal %s karakter" % MIN_PASSWORD_LENGTH,
            status=400,
        )
    if len(no_telepon) > 20:
        return response(message="no_telepon maksimal 20 karakter", status=400)

    # Role selalu customer. Nilai role dari body sengaja diabaikan.
    if fetch_one("SELECT id FROM users WHERE email = %s", (email,)):
        return response(message="Email sudah terdaftar", status=400)

    try:
        user_id = execute_insert_user(
            nama, email, hash_password(password), no_telepon, alamat
        )
    except mysql.connector.IntegrityError:
        return response(message="Email sudah terdaftar", status=400)

    catat_audit(
        "users", "INSERT", user_id,
        data_baru={"id": user_id, "email": email, "role": "customer"},
        diubah_oleh=email,
    )
    return response(
        data={"id": user_id, "email": email, "role": "customer"},
        message="SUKSES: User id=%s" % user_id,
        status=201,
    )


def execute_insert_user(nama, email, password_hash, no_telepon, alamat):
    return execute_query(
        "INSERT INTO users (nama_lengkap, email, password, role, no_telepon, alamat) "
        "VALUES (%s, %s, %s, 'customer', %s, %s)",
        (nama, email, password_hash, no_telepon, alamat),
        fetch=False,
    )


@app.route('/api/auth/login', methods=['POST'])
def login():
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    email = str(d.get('email') or '').strip().lower()
    password = d.get('password') or ''

    if not validasi_email(email) or not isinstance(password, str) or not password:
        return response(message="Email atau password salah", status=401)

    user = fetch_one(
        "SELECT id, nama_lengkap, email, password, role, no_telepon, alamat "
        "FROM users WHERE email = %s",
        (email,),
    )

    if not user or not verify_password(password, user["password"]):
        return response(message="Email atau password salah", status=401)

    if password_needs_rehash(user["password"]):
        execute_update_password(user["id"], hash_password(password))

    token, expires_in = create_access_token(user)
    data = profil_publik(user)
    data["access_token"] = token
    data["token_type"] = "Bearer"
    data["expires_in"] = expires_in

    return response(data=data, message="Login berhasil", status=200)


def execute_update_password(user_id, password_hash):
    execute_query(
        "UPDATE users SET password = %s WHERE id = %s",
        (password_hash, user_id),
        fetch=False,
    )


@app.route('/api/auth/change-password', methods=['POST'])
@token_required
def change_password():
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    password_lama = d.get('password_lama') or ''
    password_baru = d.get('password_baru') or ''

    if not isinstance(password_lama, str) or not password_lama:
        return response(message="password_lama wajib diisi", status=400)
    if not isinstance(password_baru, str) or len(password_baru) < MIN_PASSWORD_LENGTH:
        return response(
            message="Password baru minimal %s karakter" % MIN_PASSWORD_LENGTH,
            status=400,
        )
    if password_lama == password_baru:
        return response(message="Password baru harus berbeda dari password lama", status=400)

    # user_id selalu dari token, tidak dari body.
    user_id = current_user()["id"]
    user = fetch_one("SELECT password FROM users WHERE id = %s", (user_id,))
    if not user or not verify_password(password_lama, user["password"]):
        return response(message="Password lama salah", status=400)

    execute_update_password(user_id, hash_password(password_baru))
    catat_audit(
        "users", "UPDATE", user_id,
        data_baru={"id": user_id, "field": "password"},
    )
    return response(message="SUKSES: Password berhasil diubah", status=200)


@app.route('/api/users/<int:user_id>', methods=['GET'])
@token_required
def get_user(user_id):
    user = current_user()
    if user["role"] != "pemilik" and user["id"] != user_id:
        return response(message="Akses ditolak", status=403)

    results, _ = call_procedure('sp_get_user_profile', [user_id])
    data = next(iter(results), None)
    if data is None:
        return response(message="User tidak ditemukan", status=404)
    return response(data=data)


# =========================================
# PRODUK
# =========================================
@app.route('/api/products', methods=['GET'])
def list_products():
    results, _ = call_procedure('sp_get_all_produk', [])
    return response(data=results)


@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    results, _ = call_procedure('sp_get_produk_by_id', [product_id])
    data = next(iter(results), None)
    if data is None:
        return response(message="Produk tidak ditemukan", status=404)
    return response(data=data)


@app.route('/api/products', methods=['POST'])
@role_required('pemilik')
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


@app.route('/api/products/<int:product_id>', methods=['PUT'])
@role_required('pemilik')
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


@app.route('/api/products/<int:product_id>', methods=['DELETE'])
@role_required('pemilik')
def delete_product(product_id):
    _, out = call_procedure('sp_hapus_produk', [product_id], out_count=1)
    status = status_dari_pesan(out[0], sukses=200)
    if status == 200:
        catat_audit("products", "DELETE", product_id,
                    data_baru={"id": product_id})
    return response(message=out[0], status=status)


# =========================================
# PESANAN
# =========================================
@app.route('/api/orders', methods=['POST'])
@token_required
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


@app.route('/api/orders/<int:order_id>/cancel', methods=['POST'])
@token_required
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


@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
@role_required('pemilik')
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


@app.route('/api/orders/user/<int:user_id>', methods=['GET'])
@token_required
def user_orders(user_id):
    user = current_user()
    if user["role"] != "pemilik" and user["id"] != user_id:
        return response(message="Akses ditolak", status=403)

    if not fetch_one("SELECT id FROM users WHERE id = %s", (user_id,)):
        return response(message="User tidak ditemukan", status=404)

    results, _ = call_procedure('sp_get_pesanan_user', [user_id])
    return response(data=results)


@app.route('/api/orders', methods=['GET'])
@role_required('pemilik')
def all_orders():
    results, _ = call_procedure('sp_get_semua_pesanan', [])
    return response(data=results)


@app.route('/api/orders/<int:order_id>/detail', methods=['GET'])
@token_required
def order_detail(order_id):
    pesanan = ambil_pesanan(order_id)
    if pesanan is None:
        return response(message="Pesanan tidak ditemukan", status=404)

    user = current_user()
    if user["role"] != "pemilik" and pesanan["user_id"] != user["id"]:
        return response(message="Pesanan tidak ditemukan", status=404)

    results, _ = call_procedure('sp_get_detail_pesanan', [order_id])
    return response(data=results)


# =========================================
# LAPORAN & AUDIT (KHUSUS PEMILIK)
# =========================================
@app.route('/api/audit-logs', methods=['GET'])
@role_required('pemilik')
def get_audit_logs():
    results, _ = call_procedure('sp_get_audit_logs', [])
    return response(data=results)


@app.route('/api/reports/sales', methods=['GET'])
@role_required('pemilik')
def sales_report():
    start = request.args.get('start')
    end = request.args.get('end')
    if not rentang_tanggal_valid(start, end):
        return response(message="Rentang tanggal tidak valid", status=400)
    results, out = call_procedure(
        'sp_get_laporan_penjualan_harian', [start, end], out_count=2
    )
    return response(data=results, message=out[1], status=out[0])


@app.route('/api/reports/total', methods=['GET'])
@role_required('pemilik')
def total_sales():
    start = request.args.get('start')
    end = request.args.get('end')
    if not rentang_tanggal_valid(start, end):
        return response(message="Rentang tanggal tidak valid", status=400)
    results, out = call_procedure(
        'sp_get_total_penjualan', [start, end], out_count=2
    )
    return response(data=next(iter(results), None), message=out[1], status=out[0])


@app.route('/api/reports/top-products', methods=['GET'])
@role_required('pemilik')
def top_products():
    limit = sebagai_int(request.args.get('limit', 5))
    if limit is None:
        limit = 5
    limit = max(1, min(limit, 50))
    results, _ = call_procedure('sp_get_produk_terlaris', [limit])
    return response(data=results)


def rentang_tanggal_valid(start, end):
    if not start or not end:
        return False
    try:
        mulai = datetime.strptime(start, "%Y-%m-%d").date()
        selesai = datetime.strptime(end, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return False
    return mulai <= selesai


# =========================================
# ERROR HANDLER
# =========================================
@app.errorhandler(400)
def bad_request(e):
    return response(message="Request tidak valid", status=400)


@app.errorhandler(404)
def not_found(e):
    return response(message="Endpoint tidak ditemukan", status=404)


@app.errorhandler(405)
def method_not_allowed(e):
    return response(message="Method tidak diizinkan", status=405)


@app.errorhandler(500)
def server_error(e):
    return response(message="Server error", status=500)


if __name__ == '__main__':
    host = os.getenv('APP_HOST', '127.0.0.1')
    port = int(os.getenv('APP_PORT', '3000'))
    debug = os.getenv('APP_DEBUG', 'true').lower() == 'true'
    app.run(host=host, port=port, debug=debug)
