USE toko_bangunan_v2;

-- Pesanan contoh supaya riwayat, laporan, dan audit log langsung ada isinya.
INSERT INTO orders (id, user_id, tanggal_pesanan, total_harga, status_pesanan, alamat_pengiriman) VALUES
(1, 2, DATE_SUB(NOW(), INTERVAL 5 DAY), 0, 'Selesai',              'Jl. Sudirman No. 25, Bandung'),
(2, 3, DATE_SUB(NOW(), INTERVAL 3 DAY), 0, 'Selesai',              'Jl. Gatot Subroto No. 5, Surabaya'),
(3, 4, DATE_SUB(NOW(), INTERVAL 1 DAY), 0, 'Diproses',             'Jl. Ahmad Yani No. 88, Semarang'),
(4, 2, DATE_SUB(NOW(), INTERVAL 6 HOUR), 0, 'Menunggu Pembayaran', 'Jl. Sudirman No. 25, Bandung'),
(5, 5, DATE_SUB(NOW(), INTERVAL 2 DAY), 0, 'Dikirim',              'Jl. Diponegoro No. 12, Yogyakarta');

INSERT INTO order_details (order_id, product_id, jumlah, harga_satuan, subtotal) VALUES
(1, 1,  10,  65000,  650000),
(1, 5,  200, 800,    160000),
(2, 13, 4,   75000,  300000),
(2, 10, 2,   185000, 370000),
(3, 6,  20,  45000,  900000),
(4, 12, 10,  45000,  450000),
(5, 3,  2,   250000, 500000);

-- Stok awal dikurangi sesuai barang yang sudah terjual pada data contoh.
UPDATE products SET stok = stok - 10  WHERE id = 1;
UPDATE products SET stok = stok - 200 WHERE id = 5;
UPDATE products SET stok = stok - 4   WHERE id = 13;
UPDATE products SET stok = stok - 2   WHERE id = 10;
UPDATE products SET stok = stok - 20  WHERE id = 6;
UPDATE products SET stok = stok - 10  WHERE id = 12;
UPDATE products SET stok = stok - 2   WHERE id = 3;
