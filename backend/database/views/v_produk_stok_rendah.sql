DROP VIEW IF EXISTS v_produk_stok_rendah;

CREATE VIEW v_produk_stok_rendah AS
SELECT 
    id,
    nama_produk,
    stok,
    satuan,
    harga
FROM products
WHERE stok < 100 AND is_active = TRUE;