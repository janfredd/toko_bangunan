import json
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request

from db import call_procedure

load_dotenv()

app = Flask(__name__)


def response(data=None, message="OK", status=200):
    return jsonify({
        "status": status,
        "message": message,
        "data": data
    }), status


def body():
    return request.get_json(silent=True) or {}


def hasil_sukses(teks):
    return str(teks).upper().startswith("SUKSES")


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
    _, out = call_procedure('sp_register', [
        d.get('nama_lengkap', ''),
        d.get('email', ''),
        d.get('password', ''),
        d.get('no_telepon', ''),
        d.get('alamat', '')
    ], out_count=1)
    status = 201 if hasil_sukses(out[0]) else 400
    return response(message=out[0], status=status)


@app.route('/api/auth/login', methods=['POST'])
def login():
    d = body()
    results, out = call_procedure('sp_login_api', [
        d.get('email', ''),
        d.get('password', '')
    ], out_count=2)
    return response(data=next(iter(results), None), message=out[1], status=out[0])


@app.route('/api/auth/change-password', methods=['POST'])
def change_password():
    d = body()
    _, out = call_procedure('sp_change_password', [
        d.get('user_id'),
        d.get('password_lama', ''),
        d.get('password_baru', '')
    ], out_count=1)
    status = 200 if hasil_sukses(out[0]) else 400
    return response(message=out[0], status=status)


@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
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
def add_product():
    d = body()
    _, out = call_procedure('sp_tambah_produk', [
        d.get('nama_produk', ''),
        d.get('deskripsi', ''),
        d.get('harga', 0),
        d.get('stok', 0),
        d.get('satuan', 'pcs')
    ], out_count=1)
    status = 201 if hasil_sukses(out[0]) else 400
    return response(message=out[0], status=status)


@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    d = body()
    _, out = call_procedure('sp_update_produk', [
        product_id,
        d.get('nama_produk', ''),
        d.get('deskripsi', ''),
        d.get('harga', 0),
        d.get('stok', 0),
        d.get('satuan', 'pcs')
    ], out_count=1)
    status = 200 if hasil_sukses(out[0]) else 400
    return response(message=out[0], status=status)


@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    _, out = call_procedure('sp_hapus_produk', [product_id], out_count=1)
    status = 200 if hasil_sukses(out[0]) else 400
    return response(message=out[0], status=status)


# =========================================
# PESANAN
# =========================================
@app.route('/api/orders', methods=['POST'])
def create_order():
    d = body()
    items_json = json.dumps(d.get('items', []))
    _, out = call_procedure('sp_buat_pesanan', [
        d.get('user_id'),
        items_json
    ], out_count=2)

    if not hasil_sukses(out[1]):
        return response(message=out[1], status=400)

    return response(
        data={"order_id": out[0]},
        message=out[1],
        status=201
    )


@app.route('/api/orders/<int:order_id>/cancel', methods=['POST'])
def cancel_order(order_id):
    _, out = call_procedure('sp_batalkan_pesanan', [order_id], out_count=1)
    status = 200 if hasil_sukses(out[0]) else 400
    return response(message=out[0], status=status)


@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_status(order_id):
    d = body()
    _, out = call_procedure('sp_update_status_pesanan', [
        order_id, d.get('status', '')
    ], out_count=1)
    status = 200 if hasil_sukses(out[0]) else 400
    return response(message=out[0], status=status)


@app.route('/api/orders/user/<int:user_id>', methods=['GET'])
def user_orders(user_id):
    results, _ = call_procedure('sp_get_pesanan_user', [user_id])
    return response(data=results)


@app.route('/api/orders', methods=['GET'])
def all_orders():
    results, _ = call_procedure('sp_get_semua_pesanan', [])
    return response(data=results)


@app.route('/api/orders/<int:order_id>/detail', methods=['GET'])
def order_detail(order_id):
    results, _ = call_procedure('sp_get_detail_pesanan', [order_id])
    return response(data=results)


# =========================================
# LAPORAN & AUDIT
# =========================================
@app.route('/api/audit-logs', methods=['GET'])
def get_audit_logs():
    results, _ = call_procedure('sp_get_audit_logs', [])
    return response(data=results)


@app.route('/api/reports/sales', methods=['GET'])
def sales_report():
    start = request.args.get('start')
    end = request.args.get('end')
    results, out = call_procedure('sp_get_laporan_penjualan_harian', [start, end], out_count=2)
    return response(data=results, message=out[1], status=out[0])


@app.route('/api/reports/total', methods=['GET'])
def total_sales():
    start = request.args.get('start')
    end = request.args.get('end')
    results, out = call_procedure('sp_get_total_penjualan', [start, end], out_count=2)
    return response(data=next(iter(results), None), message=out[1], status=out[0])


@app.route('/api/reports/top-products', methods=['GET'])
def top_products():
    try:
        limit = int(request.args.get('limit', 5))
    except ValueError:
        limit = 5
    limit = max(1, min(limit, 50))
    results, _ = call_procedure('sp_get_produk_terlaris', [limit])
    return response(data=results)


# =========================================
# ERROR HANDLER
# =========================================
@app.errorhandler(404)
def not_found(e):
    return response(message="Endpoint tidak ditemukan", status=404)


@app.errorhandler(500)
def server_error(e):
    return response(message="Server error", status=500)


if __name__ == '__main__':
    host = os.getenv('APP_HOST', '127.0.0.1')
    port = int(os.getenv('APP_PORT', '3000'))
    debug = os.getenv('APP_DEBUG', 'true').lower() == 'true'
    app.run(host=host, port=port, debug=debug)
