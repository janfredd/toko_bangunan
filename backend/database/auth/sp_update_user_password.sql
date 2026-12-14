DROP PROCEDURE IF EXISTS sp_update_user_password;

CREATE PROCEDURE sp_update_user_password(
    IN p_user_id INT,
    IN p_password_hash VARCHAR(255),
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_count INT DEFAULT 0;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal update password';
    END;

    START TRANSACTION;

    SELECT COUNT(*) INTO v_count FROM users WHERE id = p_user_id;

    IF v_count = 0 THEN
        SET p_result = 'ERROR: User tidak ditemukan';
        ROLLBACK;
    ELSE
        UPDATE users SET password = p_password_hash WHERE id = p_user_id;
        COMMIT;
        SET p_result = 'SUKSES: Password diupdate';
    END IF;
END;
