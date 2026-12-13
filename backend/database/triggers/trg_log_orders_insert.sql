DROP TRIGGER IF EXISTS trg_log_orders_insert;

CREATE TRIGGER trg_log_orders_insert
AFTER INSERT ON orders
FOR EACH ROW
BEGIN
    INSERT INTO audit_logs (nama_tabel, aksi, record_id, data_baru)
    VALUES (
        'orders',
        'INSERT',
        NEW.id,
        JSON_OBJECT(
            'id', NEW.id,
            'user_id', NEW.user_id,
            'tanggal_pesanan', NEW.tanggal_pesanan,
            'total_harga', NEW.total_harga,
            'status_pesanan', NEW.status_pesanan,
            'alamat_pengiriman', NEW.alamat_pengiriman
        )
    );
END;