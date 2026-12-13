DROP VIEW IF EXISTS v_products_active;

CREATE VIEW v_products_active AS
SELECT id, nama_produk, deskripsi, harga, stok, satuan
FROM products
WHERE is_active = TRUE
ORDER BY nama_produk;