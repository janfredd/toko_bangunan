"""Helper bersama untuk seluruh controller."""

import mysql.connector
from flask import current_app, jsonify, request

from db import call_procedure, insert_audit_log
from security import current_user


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
        current_app.logger.warning(
            "Audit log gagal ditulis untuk %s#%s", nama_tabel, record_id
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


def ambil_pesanan(order_id):
    results, _ = call_procedure('sp_get_pesanan_by_id', [order_id])
    return next(iter(results), None)
