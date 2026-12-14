DROP PROCEDURE IF EXISTS sp_insert_audit_log;

CREATE PROCEDURE sp_insert_audit_log(
    IN p_nama_tabel VARCHAR(50),
    IN p_aksi VARCHAR(10),
    IN p_record_id INT,
    IN p_data_lama JSON,
    IN p_data_baru JSON,
    IN p_diubah_oleh VARCHAR(100),
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal menulis audit log';
    END;

    START TRANSACTION;

    INSERT INTO audit_logs
        (nama_tabel, aksi, record_id, data_lama, data_baru, diubah_oleh)
    VALUES
        (p_nama_tabel, p_aksi, p_record_id, p_data_lama, p_data_baru, p_diubah_oleh);

    COMMIT;
    SET p_result = 'SUKSES: Audit log tercatat';
END;
