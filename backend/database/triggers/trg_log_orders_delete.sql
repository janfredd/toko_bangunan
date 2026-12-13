DROP TRIGGER IF EXISTS trg_log_orders_delete;

CREATE TRIGGER trg_log_orders_delete
AFTER DELETE ON orders
FOR EACH ROW
BEGIN
    INSERT INTO audit_logs (nama_tabel, aksi, record_id, data_lama)
    VALUES (
        'orders',
        'DELETE',
        OLD.id,
        JSON_OBJECT(
            'id', OLD.id,
            'user_id', OLD.user_id,
            'tanggal_pesanan', OLD.tanggal_pesanan,
            'total_harga', OLD.total_harga,
            'status_pesanan', OLD.status_pesanan,
            'alamat_pengiriman', OLD.alamat_pengiriman
        )
    );
END;