USE toko_bangunan_v2;

-- ADMIN / APLIKASI

DROP USER IF EXISTS 'admin_toko'@'localhost';
CREATE USER 'admin_toko'@'localhost' IDENTIFIED BY 'AdminToko#2026';
GRANT ALL PRIVILEGES ON toko_bangunan_v2.* TO 'admin_toko'@'localhost';

-- KASIR

DROP USER IF EXISTS 'kasir_toko'@'localhost';
CREATE USER 'kasir_toko'@'localhost' IDENTIFIED BY 'KasirToko#2026';

GRANT SELECT ON toko_bangunan_v2.products TO 'kasir_toko'@'localhost';
GRANT SELECT ON toko_bangunan_v2.v_products TO 'kasir_toko'@'localhost';
GRANT SELECT ON toko_bangunan_v2.v_products_active TO 'kasir_toko'@'localhost';
GRANT SELECT ON toko_bangunan_v2.v_stok_produk TO 'kasir_toko'@'localhost';
GRANT SELECT ON toko_bangunan_v2.v_produk_stok_rendah TO 'kasir_toko'@'localhost';

GRANT SELECT, INSERT, UPDATE ON toko_bangunan_v2.orders TO 'kasir_toko'@'localhost';
GRANT SELECT, INSERT ON toko_bangunan_v2.order_details TO 'kasir_toko'@'localhost';

GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_buat_pesanan TO 'kasir_toko'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_update_status_pesanan TO 'kasir_toko'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_pesanan_user TO 'kasir_toko'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_semua_pesanan TO 'kasir_toko'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_detail_pesanan TO 'kasir_toko'@'localhost';


-- CUSTOMER

DROP USER IF EXISTS 'customer_app'@'localhost';
CREATE USER 'customer_app'@'localhost' IDENTIFIED BY 'CustomerApp#2026';

GRANT SELECT ON toko_bangunan_v2.v_products_active TO 'customer_app'@'localhost';

GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_register TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_login TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_login_api TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_change_password TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_buat_pesanan TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_pesanan_user TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_detail_pesanan TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_user_profile TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_produk_by_id TO 'customer_app'@'localhost';
GRANT EXECUTE ON PROCEDURE toko_bangunan_v2.sp_get_all_produk TO 'customer_app'@'localhost';

FLUSH PRIVILEGES;

SELECT User, Host FROM mysql.user
WHERE User IN ('admin_toko', 'kasir_toko', 'customer_app');
