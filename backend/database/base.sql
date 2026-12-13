USE toko_bangunan_v2;
SET NAMES utf8mb4;

-- =========================================
-- RESET TABEL
-- =========================================
DROP TABLE IF EXISTS order_details;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;

-- =========================================
-- TABEL USERS
-- =========================================
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nama_lengkap VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('customer', 'pemilik') NOT NULL,
    no_telepon VARCHAR(20),
    alamat TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_email (email),
    INDEX idx_users_role (role)
);

-- =========================================
-- TABEL PRODUCTS
-- =========================================
CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nama_produk VARCHAR(150) NOT NULL,
    deskripsi TEXT,
    harga DECIMAL(15,2) NOT NULL,
    stok INT NOT NULL DEFAULT 0,
    satuan VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_products_nama (nama_produk),
    INDEX idx_products_stok (stok),
    INDEX idx_products_active (is_active)
);

-- =========================================
-- TABEL ORDERS
-- =========================================
CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    tanggal_pesanan DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_harga DECIMAL(15,2) NOT NULL DEFAULT 0,
    status_pesanan ENUM('Menunggu Pembayaran', 'Diproses', 'Dikirim', 'Selesai', 'Dibatalkan') DEFAULT 'Menunggu Pembayaran',
    alamat_pengiriman TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_orders_user (user_id),
    INDEX idx_orders_tanggal (tanggal_pesanan),
    INDEX idx_orders_status (status_pesanan)
);

-- =========================================
-- TABEL ORDER_DETAILS
-- =========================================
CREATE TABLE order_details (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    jumlah INT NOT NULL,
    harga_satuan DECIMAL(15,2) NOT NULL,
    subtotal DECIMAL(15,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT,
    INDEX idx_detail_order (order_id),
    INDEX idx_detail_product (product_id)
);

-- =========================================
-- SEED DATA: USERS
-- Password disimpan sebagai SHA-256, bukan teks biasa.
-- =========================================
INSERT INTO users (id, nama_lengkap, email, password, role, no_telepon, alamat) VALUES
(1, 'Alex Bourbon', 'alex@gmail.com', SHA2('miawmiaw', 256), 'pemilik', '081234567890', 'Jl. Merdeka No. 10, Jakarta'),
(2, 'Budi Santoso', 'budi@gmail.com', SHA2('password123', 256), 'customer', '081234567891', 'Jl. Sudirman No. 25, Bandung'),
(3, 'Citra Dewi', 'citra@gmail.com', SHA2('password123', 256), 'customer', '081234567892', 'Jl. Gatot Subroto No. 5, Surabaya'),
(4, 'Dedi Kurniawan', 'dedi@gmail.com', SHA2('password123', 256), 'customer', '081234567893', 'Jl. Ahmad Yani No. 88, Semarang'),
(5, 'Eka Putri', 'eka@gmail.com', SHA2('password123', 256), 'customer', '081234567894', 'Jl. Diponegoro No. 12, Yogyakarta');

-- =========================================
-- SEED DATA: PRODUCTS
-- =========================================
INSERT INTO products (id, nama_produk, deskripsi, harga, stok, satuan) VALUES
(1,  'Semen Tiga Roda 40kg',   'Semen portland kualitas premium',       65000,  200, 'sak'),
(2,  'Semen Gresik 40kg',       'Semen portland untuk konstruksi umum',  63000,  150, 'sak'),
(3,  'Pasir Beton',             'Pasir halus untuk campuran beton',      250000, 50,  'm3'),
(4,  'Pasir Pasang',            'Pasir untuk pemasangan bata',           200000, 60,  'm3'),
(5,  'Batu Bata Merah',         'Bata merah ukuran standar',             800,    5000,'pcs'),
(6,  'Besi Beton 8mm',          'Besi beton ulir 8mm panjang 12m',       45000,  300, 'batang'),
(7,  'Besi Beton 10mm',         'Besi beton ulir 10mm panjang 12m',      68000,  250, 'batang'),
(8,  'Kayu Meranti 4x6',        'Kayu meranti untuk rangka',             35000,  180, 'batang'),
(9,  'Triplek 9mm',             'Triplek tebal 9mm ukuran 122x244',      120000, 90,  'lembar'),
(10, 'Cat Tembok Dulux 5kg',    'Cat tembok interior warna putih',       185000, 75,  'pail'),
(11, 'Cat Kayu Avian 1kg',      'Cat kayu warna coklat',                 55000,  120, 'kaleng'),
(12, 'Pipa PVC 3 inch',         'Pipa PVC tipe D panjang 4m',            45000,  200, 'batang'),
(13, 'Keramik 60x60 Putih',     'Keramik lantai glossy 60x60',           75000,  400, 'dus'),
(14, 'Genteng Metal',           'Genteng metal pasir warna merah',       25000,  600, 'lembar'),
(15, 'Paku Beton 5cm',          'Paku beton ukuran 5cm',                 15000,  300, 'kg');
