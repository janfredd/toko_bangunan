DROP PROCEDURE IF EXISTS sp_buat_pesanan;

CREATE PROCEDURE sp_buat_pesanan(
    IN p_user_id INT,
    IN p_items JSON,
    OUT p_order_id INT,
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_stok INT;
    DECLARE v_harga DECIMAL(15,2);
    DECLARE v_product_id INT;
    DECLARE v_jumlah INT;
    DECLARE v_i INT DEFAULT 0;
    DECLARE v_total INT;
    DECLARE v_subtotal DECIMAL(15,2);
    DECLARE v_total_harga DECIMAL(15,2) DEFAULT 0;

    DECLARE v_user_exists INT DEFAULT 0;
    DECLARE v_product_exists INT DEFAULT 0;
    
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Gagal membuat pesanan';
        SET p_order_id = -1;
    END;
    
    START TRANSACTION;
    
    SELECT COUNT(*) INTO v_user_exists FROM users WHERE id = p_user_id;
    
    IF v_user_exists = 0 THEN
        SET p_result = 'ERROR: User tidak ditemukan';
        SET p_order_id = -1;
        ROLLBACK;
    ELSE

        SET v_total = JSON_LENGTH(p_items);
        
        IF v_total IS NULL OR v_total = 0 THEN
            SET p_result = 'ERROR: Items tidak boleh kosong';
            SET p_order_id = -1;
            ROLLBACK;
        ELSE

            INSERT INTO orders (user_id, total_harga, status_pesanan, alamat_pengiriman)
            VALUES (p_user_id, 0, 'Menunggu Pembayaran', 'Alamat Default');
            
            SET p_order_id = LAST_INSERT_ID();
            

            WHILE v_i < v_total DO
                SET v_product_id = JSON_EXTRACT(p_items, CONCAT('$[', v_i, '].product_id'));
                SET v_jumlah = JSON_EXTRACT(p_items, CONCAT('$[', v_i, '].jumlah'));
                
                SELECT COUNT(*) INTO v_product_exists 
                FROM products WHERE id = v_product_id AND is_active = TRUE;
                
                IF v_product_exists = 0 THEN
                    SIGNAL SQLSTATE '45000' 
                    SET MESSAGE_TEXT = 'Produk tidak ditemukan atau tidak aktif';
                END IF;
                
                IF v_jumlah IS NULL OR v_jumlah <= 0 THEN
                    SIGNAL SQLSTATE '45000' 
                    SET MESSAGE_TEXT = 'Jumlah harus lebih dari 0';
                END IF;
                
                SELECT stok, harga INTO v_stok, v_harga 
                FROM products WHERE id = v_product_id FOR UPDATE;
                
                IF v_stok < v_jumlah THEN
                    SIGNAL SQLSTATE '45000' 
                    SET MESSAGE_TEXT = 'Stok tidak mencukupi untuk salah satu produk';
                END IF;
                
                SET v_subtotal = v_harga * v_jumlah;
                
                INSERT INTO order_details (order_id, product_id, jumlah, harga_satuan, subtotal)
                VALUES (p_order_id, v_product_id, v_jumlah, v_harga, v_subtotal);
                
                UPDATE products SET stok = stok - v_jumlah WHERE id = v_product_id;
                
                SET v_total_harga = v_total_harga + v_subtotal;
                SET v_i = v_i + 1;
            END WHILE;
            
            UPDATE orders SET total_harga = v_total_harga WHERE id = p_order_id;
            
            COMMIT;
            SET p_result = 'SUKSES: Pesanan berhasil dibuat';
        END IF;
    END IF;
END;