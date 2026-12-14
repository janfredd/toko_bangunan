DROP PROCEDURE IF EXISTS sp_get_user_by_id;

CREATE PROCEDURE sp_get_user_by_id(IN p_user_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT id, nama_lengkap, email, role, no_telepon, alamat
    FROM users
    WHERE id = p_user_id
    LIMIT 1;

    COMMIT;
END;
