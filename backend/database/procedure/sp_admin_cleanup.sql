-- Stored procedure maintenance khusus administrator/automated test.
-- EXECUTE sengaja TIDAK diberikan ke akun runtime toko_api.

DROP PROCEDURE IF EXISTS sp_admin_delete_user;

CREATE PROCEDURE sp_admin_delete_user(
    IN p_user_id INT,
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal hapus user';
    END;

    START TRANSACTION;

    DELETE FROM users WHERE id = p_user_id;
    COMMIT;
    SET p_result = 'SUKSES: User dihapus';
END;

DROP PROCEDURE IF EXISTS sp_admin_delete_user_by_email;

CREATE PROCEDURE sp_admin_delete_user_by_email(
    IN p_email VARCHAR(100),
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal hapus user';
    END;

    START TRANSACTION;

    DELETE FROM users WHERE email = p_email;
    COMMIT;
    SET p_result = 'SUKSES: User dihapus';
END;

DROP PROCEDURE IF EXISTS sp_admin_delete_audit_logs_by_actor;

CREATE PROCEDURE sp_admin_delete_audit_logs_by_actor(
    IN p_actor VARCHAR(100),
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal hapus audit log';
    END;

    START TRANSACTION;

    DELETE FROM audit_logs WHERE diubah_oleh = p_actor;
    COMMIT;
    SET p_result = 'SUKSES: Audit log dihapus';
END;
