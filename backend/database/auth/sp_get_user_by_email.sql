DROP PROCEDURE IF EXISTS sp_get_user_by_email;

CREATE PROCEDURE sp_get_user_by_email(IN p_email VARCHAR(100))
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT id, nama_lengkap, email, password, role, no_telepon, alamat
    FROM users
    WHERE email = p_email
    LIMIT 1;

    COMMIT;
END;
