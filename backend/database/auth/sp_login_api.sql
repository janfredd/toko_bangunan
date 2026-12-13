DROP PROCEDURE IF EXISTS sp_login_api;

CREATE PROCEDURE sp_login_api(
    IN p_email VARCHAR(100),
    IN p_password VARCHAR(255),
    OUT p_status INT,
    OUT p_message VARCHAR(100)
)
BEGIN
    DECLARE v_user_id INT DEFAULT NULL;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_user_id = NULL;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_status = 500;
        SET p_message = 'Gagal memproses login';
    END;

    START TRANSACTION;

    SELECT id INTO v_user_id
    FROM v_users
    WHERE email = p_email AND password = SHA2(p_password, 256)
    LIMIT 1;

    IF v_user_id IS NULL THEN
        SET p_status = 401;
        SET p_message = 'Email atau password salah';
    ELSE
        SET p_status = 200;
        SET p_message = 'Login berhasil';
        SELECT id, nama_lengkap, email, role, no_telepon, alamat
        FROM v_users
        WHERE id = v_user_id;
    END IF;

    COMMIT;
END;
