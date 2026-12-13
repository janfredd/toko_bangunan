DROP PROCEDURE IF EXISTS sp_change_password;

CREATE PROCEDURE sp_change_password(
    IN p_user_id INT,
    IN p_password_lama VARCHAR(255),
    IN p_password_baru VARCHAR(255),
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal ganti password';
    END;

    START TRANSACTION;

    SELECT COUNT(*) INTO v_count
    FROM users
    WHERE id = p_user_id AND password = SHA2(p_password_lama, 256);

    IF v_count = 0 THEN
        SET p_result = 'ERROR: Password lama salah';
        ROLLBACK;
    ELSE
        UPDATE users SET password = SHA2(p_password_baru, 256) WHERE id = p_user_id;
        COMMIT;
        SET p_result = 'SUKSES: Password berhasil diubah';
    END IF;
END;
