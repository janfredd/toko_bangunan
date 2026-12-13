DROP PROCEDURE IF EXISTS sp_update_produk;

CREATE PROCEDURE sp_update_produk(
    IN p_product_id INT,
    IN p_nama VARCHAR(150),
    IN p_deskripsi TEXT,
    IN p_harga DECIMAL(15,2),
    IN p_stok INT,
    IN p_satuan VARCHAR(20),
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal update produk';
    END;
    
    START TRANSACTION;
    
    SELECT COUNT(*) INTO v_count FROM products WHERE id = p_product_id;
    
    IF v_count = 0 THEN
        SET p_result = 'ERROR: Produk tidak ditemukan';
        ROLLBACK;
    ELSE
        UPDATE products 
        SET nama_produk = p_nama,
            deskripsi = p_deskripsi,
            harga = p_harga,
            stok = p_stok,
            satuan = p_satuan
        WHERE id = p_product_id;
        
        COMMIT;
        SET p_result = 'SUKSES: Produk diupdate';
    END IF;
END;