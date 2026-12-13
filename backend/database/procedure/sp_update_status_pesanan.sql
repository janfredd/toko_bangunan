DROP PROCEDURE IF EXISTS sp_update_status_pesanan;

CREATE PROCEDURE sp_update_status_pesanan(
    IN p_order_id INT,
    IN p_status_baru VARCHAR(50),
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal update status';
    END;
    
    START TRANSACTION;
    
    SELECT COUNT(*) INTO v_count FROM orders WHERE id = p_order_id;
    
    IF v_count = 0 THEN
        SET p_result = 'ERROR: Pesanan tidak ditemukan';
        ROLLBACK;
    ELSEIF p_status_baru NOT IN ('Menunggu Pembayaran', 'Diproses', 'Dikirim', 'Selesai', 'Dibatalkan') THEN
        SET p_result = 'ERROR: Status tidak valid';
        ROLLBACK;
    ELSE
        UPDATE orders SET status_pesanan = p_status_baru WHERE id = p_order_id;
        COMMIT;
        SET p_result = 'SUKSES: Status diupdate';
    END IF;
END;