DROP VIEW IF EXISTS v_orders;

CREATE VIEW v_orders AS
SELECT id, user_id, tanggal_pesanan, total_harga, status_pesanan, alamat_pengiriman
FROM orders;