DROP PROCEDURE IF EXISTS sp_get_semua_pesanan;

CREATE PROCEDURE sp_get_semua_pesanan()
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT * FROM v_semua_pesanan;

    COMMIT;
END;