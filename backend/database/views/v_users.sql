DROP VIEW IF EXISTS v_users;

CREATE VIEW v_users AS
SELECT id, nama_lengkap, email, password, role, no_telepon, alamat, created_at
FROM users;