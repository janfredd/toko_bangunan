DROP FUNCTION IF EXISTS fn_total_penjualan;

CREATE FUNCTION fn_total_penjualan(
    p_tanggal_mulai DATE, 
    p_tanggal_selesai DATE
) 
RETURNS DECIMAL(15,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_total DECIMAL(15,2);
    
    SELECT SUM(total_harga) INTO v_total 
    FROM v_orders
    WHERE status_pesanan = 'Selesai' 
    AND DATE(tanggal_pesanan) BETWEEN p_tanggal_mulai AND p_tanggal_selesai;
    
    RETURN IFNULL(v_total, 0);
END;