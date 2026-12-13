DROP VIEW IF EXISTS v_user_profile;

CREATE VIEW v_user_profile AS
SELECT id, nama_lengkap, email, role, no_telepon, alamat, created_at
FROM users;