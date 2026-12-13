DROP VIEW IF EXISTS v_pesanan_user;

CREATE VIEW v_pesanan_user AS
SELECT
    o.id AS id_pesanan,
    o.user_id,
    o.tanggal_pesanan,
    o.total_harga,
    o.status_pesanan,
    (SELECT COUNT(*) FROM order_details od WHERE od.order_id = o.id) AS jumlah_item
FROM orders o
ORDER BY o.tanggal_pesanan DESC;