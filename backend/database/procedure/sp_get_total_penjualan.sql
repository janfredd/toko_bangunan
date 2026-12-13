DROP PROCEDURE IF EXISTS sp_get_total_penjualan;

CREATE PROCEDURE sp_get_total_penjualan(
    IN p_tanggal_mulai DATE,
    IN p_tanggal_selesai DATE,
    OUT p_status INT,
    OUT p_message VARCHAR(100)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_status = 500;
        SET p_message = 'Gagal menghitung total penjualan';
    END;

    START TRANSACTION;

    IF p_tanggal_mulai IS NULL OR p_tanggal_selesai IS NULL OR p_tanggal_mulai > p_tanggal_selesai THEN
        SET p_status = 400;
        SET p_message = 'Rentang tanggal tidak valid';
        ROLLBACK;
    ELSE
        SELECT fn_total_penjualan(p_tanggal_mulai, p_tanggal_selesai) AS total;

        SET p_status = 200;
        SET p_message = 'OK';
        COMMIT;
    END IF;
END;