DROP PROCEDURE IF EXISTS sp_tambah_produk;

CREATE PROCEDURE sp_tambah_produk(
    IN p_nama VARCHAR(150),
    IN p_deskripsi TEXT,
    IN p_harga DECIMAL(15,2),
    IN p_stok INT,
    IN p_satuan VARCHAR(20),
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal tambah produk';
    END;

    START TRANSACTION;

    INSERT INTO products (nama_produk, deskripsi, harga, stok, satuan)
    VALUES (p_nama, p_deskripsi, p_harga, p_stok, p_satuan);

    COMMIT;

    SET p_result = CONCAT('SUKSES: Produk id=', LAST_INSERT_ID());
END;