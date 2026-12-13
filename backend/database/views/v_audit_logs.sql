DROP VIEW IF EXISTS v_audit_logs;

CREATE VIEW v_audit_logs AS
SELECT id, nama_tabel, aksi, record_id, data_lama, data_baru, diubah_oleh, waktu
FROM audit_logs
ORDER BY waktu DESC;