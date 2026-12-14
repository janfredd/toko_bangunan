DROP PROCEDURE IF EXISTS sp_get_database_stats;

CREATE PROCEDURE sp_get_database_stats()
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT
        (SELECT COUNT(*) FROM products) AS total_produk,
        (SELECT COUNT(*) FROM users) AS total_user,
        (SELECT COUNT(*) FROM orders) AS total_pesanan;

    COMMIT;
END;
