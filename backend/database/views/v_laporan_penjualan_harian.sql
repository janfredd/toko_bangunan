DROP VIEW IF EXISTS v_laporan_penjualan_harian;

CREATE VIEW v_laporan_penjualan_harian AS
SELECT 
    DATE(tanggal_pesanan) AS tanggal,
    COUNT(*) AS jumlah_pesanan,
    SUM(total_harga) AS total_pendapatan
FROM orders
WHERE status_pesanan = 'Selesai'
GROUP BY DATE(tanggal_pesanan)
ORDER BY tanggal DESC;