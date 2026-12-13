DROP PROCEDURE IF EXISTS sp_register;

CREATE PROCEDURE sp_register(
    IN p_nama VARCHAR(100),
    IN p_email VARCHAR(100),
    IN p_password VARCHAR(255),
    IN p_no_telepon VARCHAR(20),
    IN p_alamat TEXT,
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal mendaftar';
    END;

    START TRANSACTION;

    SELECT COUNT(*) INTO v_count FROM users WHERE email = p_email;

    IF v_count > 0 THEN
        SET p_result = 'ERROR: Email sudah terdaftar';
        ROLLBACK;
    ELSE
        INSERT INTO users (nama_lengkap, email, password, role, no_telepon, alamat)
        VALUES (p_nama, p_email, SHA2(p_password, 256), 'customer', p_no_telepon, p_alamat);

        COMMIT;
        SET p_result = CONCAT('SUKSES: User id=', LAST_INSERT_ID());
    END IF;
END;
