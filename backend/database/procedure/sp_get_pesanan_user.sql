DROP PROCEDURE IF EXISTS sp_get_pesanan_user;

CREATE PROCEDURE sp_get_pesanan_user(IN p_user_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT id_pesanan, tanggal_pesanan, total_harga, status_pesanan, jumlah_item
    FROM v_pesanan_user
    WHERE user_id = p_user_id;

    COMMIT;
END;