DROP VIEW IF EXISTS v_order_details;

CREATE VIEW v_order_details AS
SELECT 
    od.id,
    od.order_id,
    od.product_id,
    od.jumlah,
    od.harga_satuan,
    od.subtotal,
    p.nama_produk,
    p.satuan
FROM order_details od
JOIN products p ON od.product_id = p.id;