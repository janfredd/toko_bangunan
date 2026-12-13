DROP PROCEDURE IF EXISTS sp_get_produk_by_id;

CREATE PROCEDURE sp_get_produk_by_id(IN p_product_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;

    START TRANSACTION;

    SELECT id, nama_produk, deskripsi, harga, stok, satuan
    FROM v_products_active
    WHERE id = p_product_id;

    COMMIT;
END;