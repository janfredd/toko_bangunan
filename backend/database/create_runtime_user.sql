-- =========================================================
-- AKUN RUNTIME APLIKASI: toko_api (LEAST PRIVILEGE)
-- =========================================================
-- File ini TIDAK dijalankan otomatis oleh setup_db.py / Flask.
-- Jalankan manual sebagai administrator MySQL (root atau akun
-- yang punya privilege CREATE USER + GRANT), contoh:
--
--   mysql -u root -p < backend/database/create_runtime_user.sql
--
-- Sebelum dijalankan:
--   1. Ganti 'GANTI_PASSWORD_KUAT' dengan password kuat.
--   2. Pastikan password yang sama ditulis di backend/.env (DB_PASSWORD).
--
-- Akun lama (admin_toko, customer_app) TIDAK dihapus.
-- Akun ini hanya boleh:
--   * EXECUTE stored procedure yang dipakai Flask
--   * SELECT kolom users untuk verifikasi login / cek email
--   * INSERT kolom users untuk registrasi customer
--   * UPDATE kolom users.password untuk ganti password
--   * SELECT kolom orders untuk verifikasi kepemilikan pesanan (anti-IDOR)
--   * INSERT kolom audit_logs untuk pencatatan aktivitas backend
-- Tidak ada ALL PRIVILEGES, CREATE USER, GRANT OPTION, DROP, atau
-- privilege administrasi global.

CREATE USER IF NOT EXISTS 'toko_api'@'localhost'
    IDENTIFIED BY 'GANTI_PASSWORD_KUAT';

-- Password bisa diperbarui tanpa membuat ulang akun:
-- ALTER USER 'toko_api'@'localhost' IDENTIFIED BY 'PASSWORD_BARU';

-- ---------------------------------------------------------
-- EXECUTE stored procedure yang benar-benar dipakai API
-- ---------------------------------------------------------
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_all_produk TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_produk_by_id TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_count_users TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_database_stats TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_tambah_produk TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_update_produk TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_hapus_produk TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_buat_pesanan TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_batalkan_pesanan TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_pesanan_user TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_semua_pesanan TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_detail_pesanan TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_update_status_pesanan TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_audit_logs TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_laporan_penjualan_harian TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_total_penjualan TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_produk_terlaris TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_user_profile TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_user_by_email TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_user_by_id TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_user_password_by_id TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_insert_user TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_update_user_password TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_pesanan_by_id TO 'toko_api'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_insert_audit_log TO 'toko_api'@'localhost';

-- ---------------------------------------------------------
-- Akses tabel minimum (level kolom, bukan seluruh tabel)
-- Catatan: jalur runtime sudah memakai stored procedure. Grant tabel
-- dipertahankan agar lingkungan lama tetap kompatibel.
-- ---------------------------------------------------------
GRANT SELECT (id, nama_lengkap, email, password, role, no_telepon, alamat)
    ON toko_bangunan_v2.users TO 'toko_api'@'localhost';
GRANT INSERT (nama_lengkap, email, password, role, no_telepon, alamat)
    ON toko_bangunan_v2.users TO 'toko_api'@'localhost';
GRANT UPDATE (password)
    ON toko_bangunan_v2.users TO 'toko_api'@'localhost';

GRANT SELECT (id, user_id, status_pesanan)
    ON toko_bangunan_v2.orders TO 'toko_api'@'localhost';

GRANT INSERT (nama_tabel, aksi, record_id, data_lama, data_baru, diubah_oleh)
    ON toko_bangunan_v2.audit_logs TO 'toko_api'@'localhost';

FLUSH PRIVILEGES;

-- ---------------------------------------------------------
-- Verifikasi (jalankan manual setelah GRANT)
-- ---------------------------------------------------------
-- SHOW GRANTS FOR 'toko_api'@'localhost';
