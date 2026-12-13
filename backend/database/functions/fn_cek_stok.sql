DROP FUNCTION IF EXISTS fn_cek_stok;

CREATE FUNCTION fn_cek_stok(p_product_id INT) 
RETURNS INT
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_stok INT;
    SELECT stok INTO v_stok FROM v_stok_produk WHERE id = p_product_id;
    RETURN IFNULL(v_stok, 0);
END;