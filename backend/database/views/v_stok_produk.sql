DROP VIEW IF EXISTS v_stok_produk;

CREATE VIEW v_stok_produk AS
SELECT id, nama_produk, stok, satuan
FROM products;