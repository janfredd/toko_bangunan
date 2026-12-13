import json
import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Membuat koneksi baru ke MySQL."""
    user = os.getenv('DB_USER', '')
    password = os.getenv('DB_PASSWORD', '')
    database = os.getenv('DB_NAME', '')

    if not user or not password or not database:
        raise RuntimeError(
            "DB_USER, DB_PASSWORD, dan DB_NAME di .env wajib diisi. "
            "Jalankan setup_db.py kalau database belum dibuat."
        )

    return mysql.connector.connect(
        host=os.getenv('DB_HOST', '127.0.0.1'),
        port=int(os.getenv('DB_PORT', 3306)),
        user=user,
        password=password,
        database=database
    )


def call_procedure(proc_name, args, out_count=0):
    """
    Panggil stored procedure.
    - args: list parameter IN
    - out_count: jumlah parameter OUT
    Return: (result_rows, out_values)
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        full_args = list(args) + [0] * out_count
        result_args = cursor.callproc(proc_name, full_args)
        conn.commit()

        results = []
        for result in cursor.stored_results():
            results.extend(result.fetchall())

        if out_count > 0:
            if isinstance(result_args, dict):
                out_values = list(result_args.values())[-out_count:]
            else:
                out_values = list(result_args[len(args):])
        else:
            out_values = []

        return results, out_values
    finally:
        cursor.close()
        conn.close()


def execute_query(sql, params=None, fetch=True):
    """Jalankan query biasa (SELECT/INSERT/UPDATE/DELETE)."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params or ())
        if fetch:
            return cursor.fetchall()
        conn.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def execute_function(sql, params=None):
    """Jalankan query yang memanggil function."""
    return execute_query(sql, params)


def fetch_one(sql, params=None):
    """Ambil satu baris hasil query, atau None."""
    rows = execute_query(sql, params)
    return rows[0] if rows else None


def insert_audit_log(nama_tabel, aksi, record_id, data_lama=None,
                     data_baru=None, diubah_oleh="system"):
    """Catat aktivitas penting tanpa pernah menyimpan password/JWT."""
    execute_query(
        "INSERT INTO audit_logs "
        "(nama_tabel, aksi, record_id, data_lama, data_baru, diubah_oleh) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (
            nama_tabel,
            aksi,
            record_id,
            json.dumps(data_lama, default=str) if data_lama is not None else None,
            json.dumps(data_baru, default=str) if data_baru is not None else None,
            diubah_oleh,
        ),
        fetch=False,
    )
