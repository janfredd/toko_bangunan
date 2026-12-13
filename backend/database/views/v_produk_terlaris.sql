DROP VIEW IF EXISTS v_produk_terlaris;

CREATE VIEW v_produk_terlaris AS
SELECT
    p.id AS product_id,
    p.nama_produk,
    p.satuan,
    SUM(od.jumlah) AS total_terjual,
    SUM(od.subtotal) AS total_pendapatan
FROM order_details od
JOIN products p ON p.id = od.product_id
JOIN orders o ON o.id = od.order_id
WHERE o.status_pesanan <> 'Dibatalkan'
GROUP BY p.id, p.nama_produk, p.satuan
ORDER BY total_terjual DESC;
