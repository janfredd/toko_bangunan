DROP FUNCTION IF EXISTS fn_hitung_total_pesanan;

CREATE FUNCTION fn_hitung_total_pesanan(p_order_id INT) 
RETURNS DECIMAL(15,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_total DECIMAL(15,2);
    SELECT SUM(subtotal) INTO v_total FROM v_order_details WHERE order_id = p_order_id;
    RETURN IFNULL(v_total, 0);
END;