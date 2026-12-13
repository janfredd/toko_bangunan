DROP TRIGGER IF EXISTS trg_after_update_order_detail;

CREATE TRIGGER trg_after_update_order_detail
AFTER UPDATE ON order_details
FOR EACH ROW
BEGIN
    UPDATE orders 
    SET total_harga = (
        SELECT IFNULL(SUM(subtotal), 0) 
        FROM order_details 
        WHERE order_id = NEW.order_id
    )
    WHERE id = NEW.order_id;
END;