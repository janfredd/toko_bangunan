DROP PROCEDURE IF EXISTS sp_get_detail_pesanan;

CREATE PROCEDURE sp_get_detail_pesanan(IN p_order_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT 
        nama_produk,
        jumlah,
        harga_satuan,
        subtotal
    FROM v_order_details
    WHERE order_id = p_order_id;

    COMMIT;
END;