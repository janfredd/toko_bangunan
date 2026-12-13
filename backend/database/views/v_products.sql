DROP VIEW IF EXISTS v_products;

CREATE VIEW v_products AS
SELECT id, nama_produk, deskripsi, harga, stok, satuan, is_active, created_at, updated_at
FROM products;