import argparse
import getpass
import os
import re
import sys
from pathlib import Path

import mysql.connector
from mysql.connector.constants import ClientFlag
from dotenv import load_dotenv

from db import call_procedure

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "database"
ENV_FILE = BASE_DIR / ".env"

SCHEMA_FILES = [
    "base.sql",
    "audit_logs.sql",
    "views/v_users.sql",
    "views/v_user_profile.sql",
    "views/v_products.sql",
    "views/v_products_active.sql",
    "views/v_stok_produk.sql",
    "views/v_produk_stok_rendah.sql",
    "views/v_orders.sql",
    "views/v_order_details.sql",
    "views/v_pesanan_user.sql",
    "views/v_semua_pesanan.sql",
    "views/v_nota_pesanan.sql",
    "views/v_laporan_penjualan_harian.sql",
    "views/v_audit_logs.sql",
    "views/v_produk_terlaris.sql",
    "functions/fn_cek_stok.sql",
    "functions/fn_hitung_total_pesanan.sql",
    "functions/fn_total_penjualan.sql",
    "auth/sp_register.sql",
    "auth/sp_login.sql",
    "auth/sp_login_api.sql",
    "auth/sp_change_password.sql",
    "auth/sp_get_user_profile.sql",
    "auth/sp_get_user_by_email.sql",
    "auth/sp_get_user_by_id.sql",
    "auth/sp_get_user_password_by_id.sql",
    "auth/sp_insert_user.sql",
    "auth/sp_update_user_password.sql",
    "procedure/sp_get_all_produk.sql",
    "procedure/sp_get_produk_by_id.sql",
    "procedure/sp_count_users.sql",
    "procedure/sp_get_database_stats.sql",
    "procedure/sp_tambah_produk.sql",
    "procedure/sp_update_produk.sql",
    "procedure/sp_hapus_produk.sql",
    "procedure/sp_buat_pesanan.sql",
    "procedure/sp_batalkan_pesanan.sql",
    "procedure/sp_get_pesanan_user.sql",
    "procedure/sp_get_semua_pesanan.sql",
    "procedure/sp_get_detail_pesanan.sql",
    "procedure/sp_get_pesanan_by_id.sql",
    "procedure/sp_update_status_pesanan.sql",
    "procedure/sp_get_audit_logs.sql",
    "procedure/sp_insert_audit_log.sql",
    "procedure/sp_get_laporan_penjualan_harian.sql",
    "procedure/sp_get_total_penjualan.sql",
    "procedure/sp_get_produk_terlaris.sql",
    "procedure/sp_admin_cleanup.sql",
    "triggers/trg_log_orders_insert.sql",
    "triggers/trg_log_orders_update.sql",
    "triggers/trg_log_orders_delete.sql",
    "triggers/trg_after_insert_order_detail.sql",
    "triggers/trg_after_update_order_detail.sql",
    "triggers/trg_after_delete_order_detail.sql",
    "seed.sql",
    "user_privilege.sql",
]

MULTI_FLAGS = [ClientFlag.MULTI_STATEMENTS]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Membuat ulang database toko bangunan dari file SQL."
    )
    parser.add_argument("--root-user", default=None, help="User admin MySQL (default: root)")
    parser.add_argument("--root-password", default=None, help="Password admin MySQL")
    parser.add_argument(
        "--new-root-password",
        default=None,
        help="Password baru kalau user admin MySQL masih tanpa password",
    )
    return parser.parse_args()


def read_env():
    if not ENV_FILE.exists():
        raise SystemExit("File backend/.env tidak ditemukan. Salin dari .env.example dulu.")

    load_dotenv(ENV_FILE)

    cfg = {
        "app_host": os.getenv("APP_HOST", "127.0.0.1"),
        "app_port": os.getenv("APP_PORT", "3000"),
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", ""),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", ""),
    }

    kosong = [k for k in ("user", "password", "database") if not cfg[k]]
    if kosong:
        raise SystemExit("Nilai berikut di .env masih kosong: " + ", ".join(kosong))

    if cfg["user"].lower() == "root":
        raise SystemExit("DB_USER di .env tidak boleh root. Pakai user aplikasi seperti admin_toko.")

    return cfg


def connect(cfg, user, password, database=None):
    return mysql.connector.connect(
        host=cfg["host"],
        port=cfg["port"],
        user=user,
        password=password,
        database=database,
        client_flags=MULTI_FLAGS,
        autocommit=True,
    )


def ask_root_credentials(args):
    root_user = args.root_user
    if not root_user:
        root_user = input("User admin MySQL [root]: ").strip() or "root"

    if not re.fullmatch(r"[A-Za-z0-9_]+", root_user):
        raise SystemExit("Nama user admin hanya boleh berisi huruf, angka, dan garis bawah.")

    if args.root_password is not None:
        root_password = args.root_password
    else:
        root_password = getpass.getpass("Password MySQL untuk %s: " % root_user)

    return root_user, root_password


def open_root(cfg, root_user, root_password):
    try:
        return connect(cfg, root_user, root_password)
    except mysql.connector.Error as err:
        raise SystemExit(
            "Gagal login sebagai %s. Cek user/password admin MySQL. Detail: %s"
            % (root_user, err)
        )


def run_sql_file(cursor, relative_path):
    path = DB_DIR / relative_path
    if not path.exists():
        raise SystemExit("File SQL tidak ditemukan: %s" % path)

    sql = path.read_text(encoding="utf-8")
    cursor.execute(sql)

    while True:
        if cursor.with_rows:
            cursor.fetchall()
        if not cursor.nextset():
            break


def pastikan_password_root(root_cursor, root_user, root_password, args):
    if root_password:
        return root_password

    print("User admin MySQL belum memakai password.")
    new_password = args.new_root_password
    if new_password is None:
        new_password = getpass.getpass("Masukkan password baru untuk %s: " % root_user)
        ulangi = getpass.getpass("Ulangi password baru: ")
        if not new_password or new_password != ulangi:
            raise SystemExit("Password baru kosong atau tidak sama. Setup dibatalkan.")

    root_cursor.execute(
        "ALTER USER '%s'@'localhost' IDENTIFIED BY %%s" % root_user,
        (new_password,),
    )
    root_cursor.execute("FLUSH PRIVILEGES")
    print("Password user admin MySQL sudah dipasang.")
    return new_password


def main():
    args = parse_args()
    cfg = read_env()
    root_user, root_password = ask_root_credentials(args)

    print("Menghubungkan ke MySQL %s:%s sebagai %s..." % (cfg["host"], cfg["port"], root_user))
    root = open_root(cfg, root_user, root_password)
    root_cursor = root.cursor()

    try:
        print("Membuat ulang database %s..." % cfg["database"])
        run_sql_file(root_cursor, "00_create_database.sql")
        root_cursor.execute("USE `%s`" % cfg["database"])

        for name in SCHEMA_FILES:
            print("  -> %s" % name)
            run_sql_file(root_cursor, name)

        pastikan_password_root(root_cursor, root_user, root_password, args)
    finally:
        root_cursor.close()
        root.close()

    print("Mengecek koneksi memakai user aplikasi (%s)..." % cfg["user"])
    stats, _ = call_procedure('sp_get_database_stats', [])
    stat = stats[0]
    produk = stat["total_produk"]
    user = stat["total_user"]
    pesanan = stat["total_pesanan"]

    print("")
    print("Database siap dipakai.")
    print("  Produk   : %s" % produk)
    print("  User     : %s" % user)
    print("  Pesanan  : %s" % pesanan)
    print("  API      : http://%s:%s" % (cfg["app_host"], cfg["app_port"]))
    print("")
    print("Jalankan API dengan: python app.py")


if __name__ == "__main__":
    try:
        main()
    except mysql.connector.Error as err:
        print("Setup gagal: %s" % err)
        sys.exit(1)
