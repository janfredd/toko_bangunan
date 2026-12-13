DROP PROCEDURE IF EXISTS sp_batalkan_pesanan;

CREATE PROCEDURE sp_batalkan_pesanan(
    IN p_order_id INT,
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_status VARCHAR(50);
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_product_id INT;
    DECLARE v_jumlah INT;
    
    DECLARE cur_items CURSOR FOR
        SELECT product_id, jumlah FROM order_details WHERE order_id = p_order_id;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal membatalkan pesanan';
    END;
    
    START TRANSACTION;
    
    SELECT status_pesanan INTO v_status FROM orders WHERE id = p_order_id FOR UPDATE;
    
    IF v_status IS NULL THEN
        SET p_result = 'ERROR: Pesanan tidak ditemukan';
        ROLLBACK;
    ELSEIF v_status IN ('Selesai', 'Dikirim', 'Dibatalkan') THEN
        SET p_result = CONCAT('ERROR: Pesanan berstatus ', v_status, ' tidak bisa dibatalkan');
        ROLLBACK;
    ELSE
        OPEN cur_items;
        read_loop: LOOP
            FETCH cur_items INTO v_product_id, v_jumlah;
            IF done THEN
                LEAVE read_loop;
            END IF;
            UPDATE products SET stok = stok + v_jumlah WHERE id = v_product_id;
        END LOOP;
        CLOSE cur_items;
        
        UPDATE orders SET status_pesanan = 'Dibatalkan' WHERE id = p_order_id;
        
        COMMIT;
        SET p_result = 'SUKSES: Pesanan dibatalkan';
    END IF;
END;