
CREATE PROCEDURE sp_hapus_user(
    IN p_user_id INT,
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    DECLARE v_dipakai INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal hapus user';
    END;
    
    START TRANSACTION;
    
    SELECT COUNT(*) INTO v_count FROM users WHERE id = p_user_id;
    
    IF v_count = 0 THEN
        SET p_result = 'ERROR: User tidak ditemukan';
        ROLLBACK;
    ELSE
        SELECT COUNT(*) INTO v_dipakai FROM order_details WHERE user_id = p_user_id;
        
        IF v_dipakai > 0 THEN
            UPDATE users SET is_active = FALSE WHERE id = p_user_id;
            SET p_result = 'SUKSES: User dinonaktifkan (soft delete)';
        ELSE
            DELETE FROM users WHERE id = p_user_id;
            SET p_result = 'SUKSES: User dihapus permanen';
        END IF;
        
        COMMIT;
    END IF;
END;