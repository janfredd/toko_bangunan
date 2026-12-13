DROP PROCEDURE IF EXISTS sp_get_user_profile;

CREATE PROCEDURE sp_get_user_profile(IN p_user_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT * FROM v_user_profile
    WHERE id = p_user_id;

    COMMIT;
END;