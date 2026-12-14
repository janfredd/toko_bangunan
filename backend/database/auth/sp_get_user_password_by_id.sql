DROP PROCEDURE IF EXISTS sp_get_user_password_by_id;

CREATE PROCEDURE sp_get_user_password_by_id(IN p_user_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT password
    FROM users
    WHERE id = p_user_id
    LIMIT 1;

    COMMIT;
END;
