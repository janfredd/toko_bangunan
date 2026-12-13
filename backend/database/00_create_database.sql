-- Jalankan file ini sebagai root tanpa memilih database.
-- Database dibuat ulang supaya hasil setup selalu konsisten.
DROP DATABASE IF EXISTS toko_bangunan_v2;

CREATE DATABASE toko_bangunan_v2
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
