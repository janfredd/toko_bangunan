DROP TRIGGER IF EXISTS trg_after_delete_order_detail;

CREATE TRIGGER trg_after_delete_order_detail
AFTER DELETE ON order_details
FOR EACH ROW
BEGIN
    UPDATE orders 
    SET total_harga = (
        SELECT IFNULL(SUM(subtotal), 0) 
        FROM order_details 
        WHERE order_id = OLD.order_id
    )
    WHERE id = OLD.order_id;
END;