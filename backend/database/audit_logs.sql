USE toko_bangunan_v2;

DROP TABLE IF EXISTS audit_logs;

CREATE TABLE audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nama_tabel VARCHAR(50) NOT NULL,
    aksi ENUM('INSERT', 'UPDATE', 'DELETE') NOT NULL,
    record_id INT NOT NULL,
    data_lama JSON,
    data_baru JSON,
    diubah_oleh VARCHAR(100) DEFAULT 'system',
    waktu TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_audit_tabel (nama_tabel),
    INDEX idx_audit_aksi (aksi),
    INDEX idx_audit_waktu (waktu),
    INDEX idx_audit_record (record_id)
);
