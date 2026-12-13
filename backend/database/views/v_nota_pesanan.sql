DROP VIEW IF EXISTS v_nota_pesanan;

CREATE VIEW v_nota_pesanan AS
SELECT 
    o.id AS id_pesanan,
    o.tanggal_pesanan,
    u.nama_lengkap AS nama_customer,
    u.no_telepon,
    p.nama_produk,
    od.jumlah,
    od.harga_satuan,
    od.subtotal,
    o.total_harga,
    o.status_pesanan,
    o.alamat_pengiriman
FROM orders o
JOIN users u ON o.user_id = u.id
JOIN order_details od ON o.id = od.order_id
JOIN products p ON od.product_id = p.id;