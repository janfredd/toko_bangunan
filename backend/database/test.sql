USE toko_bangunan_v2;

-- =========================================
-- CEK ISI DATABASE
-- =========================================
SELECT 'users' AS tabel, COUNT(*) AS jumlah FROM users
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_details', COUNT(*) FROM order_details
UNION ALL SELECT 'audit_logs', COUNT(*) FROM audit_logs;

-- =========================================
-- CEK VIEW
-- =========================================
SELECT * FROM v_produk_stok_rendah;
SELECT * FROM v_produk_terlaris LIMIT 5;
SELECT * FROM v_laporan_penjualan_harian;

-- =========================================
-- CEK FUNCTION
-- =========================================
SELECT fn_cek_stok(1) AS stok_semen;
SELECT fn_hitung_total_pesanan(1) AS total_order_1;

-- =========================================
-- CEK PROCEDURE
-- =========================================
CALL sp_login('budi@gmail.com', 'password123', @status, @message);
SELECT @status AS status_login, @message AS pesan_login;

CALL sp_get_user_profile(2);
CALL sp_get_all_produk();
CALL sp_get_pesanan_user(2);
CALL sp_get_detail_pesanan(1);
CALL sp_get_produk_terlaris(5);
