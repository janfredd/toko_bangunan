DROP PROCEDURE IF EXISTS sp_get_produk_terlaris;

CREATE PROCEDURE sp_get_produk_terlaris(IN p_limit INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT *
    FROM v_produk_terlaris
    LIMIT p_limit;

    COMMIT;
END;
