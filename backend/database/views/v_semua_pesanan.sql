DROP VIEW IF EXISTS v_semua_pesanan;

CREATE VIEW v_semua_pesanan AS
SELECT
    o.id AS id_pesanan,
    o.tanggal_pesanan,
    u.nama_lengkap AS nama_customer,
    o.total_harga,
    o.status_pesanan
FROM orders o
JOIN v_users u ON o.user_id = u.id
ORDER BY o.tanggal_pesanan DESC;