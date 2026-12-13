DROP PROCEDURE IF EXISTS sp_get_laporan_penjualan_harian;

CREATE PROCEDURE sp_get_laporan_penjualan_harian(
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
        SET p_message = 'Gagal mengambil laporan penjualan';
    END;

    START TRANSACTION;

    IF p_tanggal_mulai IS NULL OR p_tanggal_selesai IS NULL OR p_tanggal_mulai > p_tanggal_selesai THEN
        SET p_status = 400;
        SET p_message = 'Rentang tanggal tidak valid';
        ROLLBACK;
    ELSE
        SELECT *
        FROM v_laporan_penjualan_harian
        WHERE tanggal BETWEEN p_tanggal_mulai AND p_tanggal_selesai;

        SET p_status = 200;
        SET p_message = 'OK';
        COMMIT;
    END IF;
END;