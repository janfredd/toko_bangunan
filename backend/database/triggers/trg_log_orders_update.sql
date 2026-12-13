DROP TRIGGER IF EXISTS trg_log_orders_update;

CREATE TRIGGER trg_log_orders_update
AFTER UPDATE ON orders
FOR EACH ROW
BEGIN
    INSERT INTO audit_logs (nama_tabel, aksi, record_id, data_lama, data_baru)
    VALUES (
        'orders',
        'UPDATE',
        NEW.id,
        JSON_OBJECT(
            'id', OLD.id,
            'user_id', OLD.user_id,
            'tanggal_pesanan', OLD.tanggal_pesanan,
            'total_harga', OLD.total_harga,
            'status_pesanan', OLD.status_pesanan,
            'alamat_pengiriman', OLD.alamat_pengiriman
        ),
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