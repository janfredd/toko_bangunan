DROP PROCEDURE IF EXISTS sp_hapus_produk;

CREATE PROCEDURE sp_hapus_produk(
    IN p_product_id INT,
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    DECLARE v_dipakai INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal hapus produk';
    END;
    
    START TRANSACTION;
    
    SELECT COUNT(*) INTO v_count FROM products WHERE id = p_product_id;
    
    IF v_count = 0 THEN
        SET p_result = 'ERROR: Produk tidak ditemukan';
        ROLLBACK;
    ELSE
        SELECT COUNT(*) INTO v_dipakai FROM order_details WHERE product_id = p_product_id;
        
        IF v_dipakai > 0 THEN
            UPDATE products SET is_active = FALSE WHERE id = p_product_id;
            SET p_result = 'SUKSES: Produk dinonaktifkan (soft delete)';
        ELSE
            DELETE FROM products WHERE id = p_product_id;
            SET p_result = 'SUKSES: Produk dihapus permanen';
        END IF;
        
        COMMIT;
    END IF;
END;