DROP PROCEDURE IF EXISTS sp_get_pesanan_by_id;

CREATE PROCEDURE sp_get_pesanan_by_id(IN p_order_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT id, user_id, total_harga, status_pesanan
    FROM orders
    WHERE id = p_order_id
    LIMIT 1;

    COMMIT;
END;
