# Security Implementation - Toko Bangunan API

Dokumen ini menjelaskan autentikasi JWT, RBAC dua role, perlindungan IDOR,
akun database runtime, konfigurasi environment, dan cara pengujian.

## 1. Ringkasan Perubahan

Yang ditambahkan/diubah tanpa membangun ulang aplikasi:

- `backend/security.py` (baru): hashing password, JWT, decorator `token_required`
  dan `role_required`, validasi user dari token.
- `backend/db.py`: helper `fetch_one`, `insert_audit_log`; fungsi lama tetap.
- `backend/app.py`: seluruh route diberi autentikasi/RBAC, validasi input,
  dan pengecekan kepemilikan data (anti-IDOR).
- `backend/database/create_runtime_user.sql` (baru): akun MySQL `toko_api`
  dengan privilege minimum. **Tidak dijalankan otomatis.**
- `backend/tests/test_security.py` (baru): automated security tests.
- `backend/.env.example`: variabel JWT ditambahkan, kredensial asli dihapus.
- `docs/postman/*`: Bearer token otomatis + folder RBAC Test.
- Stored procedure, function, view, trigger, dan skema tabel **tidak diubah**.

Tidak ada reset database dan tidak ada data yang dihapus.

## 2. Arsitektur Role

Aplikasi hanya memiliki dua role: `pemilik` dan `customer`.
Akses administrator server/MySQL berada di luar autentikasi aplikasi.

### Matriks Hak Akses

| Method | Endpoint | Publik | Customer | Pemilik |
|--------|----------|:------:|:--------:|:-------:|
| GET | `/api`, `/api/health` | ya | ya | ya |
| POST | `/api/auth/register` | ya | ya | ya |
| POST | `/api/auth/login` | ya | ya | ya |
| GET | `/api/products` | ya | ya | ya |
| GET | `/api/products/<id>` | ya | ya | ya |
| POST | `/api/auth/change-password` | tidak | sendiri | sendiri |
| GET | `/api/users/<id>` | tidak | hanya id sendiri | semua |
| POST | `/api/orders` | tidak | atas nama sendiri | atas nama sendiri |
| GET | `/api/orders/user/<id>` | tidak | hanya id sendiri | semua |
| GET | `/api/orders/<id>/detail` | tidak | pesanan sendiri | semua |
| POST | `/api/orders/<id>/cancel` | tidak | pesanan sendiri | semua |
| GET | `/api/orders` | tidak | ditolak 403 | ya |
| PUT | `/api/orders/<id>/status` | tidak | ditolak 403 | ya |
| POST/PUT/DELETE | `/api/products` | tidak | ditolak 403 | ya |
| GET | `/api/reports/*` | tidak | ditolak 403 | ya |
| GET | `/api/audit-logs` | tidak | ditolak 403 | ya |

Status HTTP: `401` belum login/token tidak valid, `403` terautentikasi tetapi
tidak berhak, `404` resource tidak ditemukan/tidak boleh diketahui keberadaannya.

## 3. Autentikasi JWT

- Password baru disimpan dengan Werkzeug password hashing (scrypt).
- Password lama berupa SHA-256 (data demo) tetap bisa login sekali, lalu
  otomatis di-rehash ke format Werkzeug saat login berhasil.
- Login mengembalikan `access_token` di dalam `data`, beserta `token_type`
  dan `expires_in`. Profil user juga tetap dikembalikan agar kompatibel
  dengan response sebelumnya.
- Token memuat `sub` (user id), `role`, `email`, `iat`, `exp`, `type`.
- Signature HS256 memakai `JWT_SECRET_KEY` dari environment.
- Masa berlaku memakai `JWT_ACCESS_TOKEN_EXPIRES` (detik).
- Setiap request privat memvalidasi signature, expiry, keberadaan user,
  dan kecocokan role user di database dengan role di token.
- `user_id` dan `role` dari body/URL tidak pernah dipakai sebagai identitas.
- Password hash tidak pernah dikembalikan API.

Header:

```
Authorization: Bearer <access_token>
```

## 4. Middleware RBAC

`backend/security.py` menyediakan:

- `@token_required` - endpoint wajib login; mengisi `g.current_user`.
- `@role_required('pemilik')` - wajib login + role tertentu; 403 jika salah role.

Contoh:

```python
@app.route('/api/audit-logs', methods=['GET'])
@role_required('pemilik')
def get_audit_logs():
    ...
```

Pembatasan dilakukan di backend, bukan hanya menyembunyikan menu frontend.

## 5. Pencegahan IDOR

- `POST /api/orders`: `user_id` diambil dari JWT; `user_id` di body diabaikan.
- `GET /api/orders/user/<id>`: customer hanya boleh id sendiri; selain itu 403.
- `GET /api/orders/<id>/detail`: customer dicek sebagai pemilik pesanan;
  pesanan orang lain dijawab 404 agar keberadaannya tidak bocor.
- `POST /api/orders/<id>/cancel`: kepemilikan dicek sebelum pembatalan;
  status pesanan tetap divalidasi oleh `sp_batalkan_pesanan`.
- `GET /api/users/<id>`: customer hanya profil sendiri; pemilik boleh semua.
- `POST /api/auth/change-password`: `user_id` selalu dari token.
- `PUT /api/orders/<id>/status`: hanya pemilik; pesanan `Dibatalkan` tidak
  bisa diubah lagi.
- Harga pesanan dihitung ulang dari tabel `products` oleh `sp_buat_pesanan`;
  field `harga`/`subtotal` dari body tidak dipakai.
- Registrasi selalu membuat role `customer`; field `role` di body diabaikan.

## 6. Akun Database Runtime `toko_api`

Akun `admin_toko`, `kasir_toko`, dan `customer_app` tidak dihapus.

`toko_api` hanya mendapat:

- `EXECUTE` pada procedure yang dipakai Flask.
- `SELECT` kolom tertentu pada `users` (verifikasi login/cek email).
- `INSERT` kolom tertentu pada `users` (registrasi customer).
- `UPDATE (password)` pada `users` (ganti password).
- `SELECT (id, user_id, status_pesanan)` pada `orders` (anti-IDOR).
- `INSERT` kolom tertentu pada `audit_logs` (audit aktivitas backend).

Tidak ada `ALL PRIVILEGES`, `CREATE USER`, `GRANT OPTION`, `DROP`, atau
privilege global. Semua stored procedure memakai `SQL SECURITY DEFINER`
(definer `root@localhost`), sehingga `toko_api` cukup memiliki `EXECUTE`.

### Cara membuat akun (manual, wajib)

1. Buka `backend/database/create_runtime_user.sql`.
2. Ganti `GANTI_PASSWORD_KUAT` dengan password kuat.
3. Jalankan sebagai administrator MySQL:

   ```bash
   mysql -u root -p < backend/database/create_runtime_user.sql
   ```

4. Verifikasi:

   ```sql
   SHOW GRANTS FOR 'toko_api'@'localhost';
   ```

5. Isi `backend/.env`:

   ```env
   DB_USER=toko_api
   DB_PASSWORD=password_yang_sama_dengan_sql
   ```

6. Uji koneksi dan uji penolakan privilege administratif:

   ```bash
   mysql -u toko_api -p -h 127.0.0.1 toko_bangunan_v2 -e "CALL sp_get_all_produk();"
   ```

   Perintah berikut **harus ditolak**:

   ```bash
   mysql -u toko_api -p -e "CREATE DATABASE percobaan;"
   mysql -u toko_api -p -e "GRANT SELECT ON toko_bangunan_v2.* TO 'toko_api'@'localhost';"
   ```

`setup_db.py` sengaja **tidak** menjalankan file ini.

## 7. Konfigurasi Environment

`backend/.env.example`:

```env
APP_HOST=127.0.0.1
APP_PORT=3000
APP_DEBUG=true

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=toko_api
DB_PASSWORD=ganti_dengan_password_kuat
DB_NAME=toko_bangunan_v2

JWT_SECRET_KEY=ganti_dengan_secret_random_panjang
JWT_ACCESS_TOKEN_EXPIRES=3600
```

- `.env` sudah ada di `.gitignore`.
- `APP_DEBUG=true` hanya untuk development; production gunakan `false`.
- Generate JWT secret:

  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(48))"
  ```

- Jangan menulis password/secret asli ke source code atau dokumentasi.

## 8. Menjalankan Aplikasi

```bash
cd backend
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Pastikan akun `toko_api` sudah dibuat dan `.env` sudah diisi sebelum menjalankan.
Selama akun belum dibuat, API akan gagal konek ke database.

## 9. Menjalankan Automated Tests

```bash
cd backend
python -m unittest discover -s tests -v
```

Hasil terakhir: **15 test lulus**.

Catatan:

- Test membuat customer, pesanan, dan produk sementara lalu membersihkannya.
- Cleanup penuh (hapus user uji) memerlukan user DB dengan privilege `DELETE`
  (misalnya `admin_toko`). Dengan `toko_api`, test tetap berjalan tetapi data
  uji dapat tertinggal karena `toko_api` sengaja tidak punya `DELETE`.
- Untuk menjalankan test dengan akun admin, timpa environment sebelum start:

  ```powershell
  $env:DB_USER='admin_toko'; $env:DB_PASSWORD='<password>'; python -m unittest discover -s tests -v
  ```

- Database development tidak di-reset.

## 10. Pengujian di Postman

1. Import `docs/postman/toko-bangunan.postman_collection.json` dan
   `docs/postman/toko-bangunan-local.postman_environment.json`.
2. Pilih environment **Toko Bangunan Local**.
3. Jalankan **Auth -> Login Customer** lalu **Auth -> Login Pemilik**.
   Script menyimpan `accessToken`, `customerToken`, `pemilikToken`, `userId`,
   `customerUserId`, dan `pemilikUserId` dari response login (bukan hardcoded).
4. Semua request privat otomatis memakai `Authorization: Bearer {{accessToken}}`.
5. Folder **RBAC Test (Pemilik vs Customer)** menguji 200 untuk pemilik dan
   403 untuk customer pada endpoint sensitif, termasuk IDOR profil/pesanan.

Login response sekarang berisi `access_token`; endpoint dan method lama tetap.

## 11. Audit Log

- Hanya pemilik terautentikasi yang boleh membaca `/api/audit-logs`.
- Backend mencatat registrasi, ganti password, perubahan produk, pembatalan
  pesanan, dan perubahan status pesanan.
- Trigger existing tetap mencatat perubahan tabel `orders`.
- Password, JWT, dan nilai sensitif tidak pernah ditulis ke audit log.
- Tidak ada endpoint penghapusan audit log.

## 12. Perubahan Data dan Kompatibilitas

- Tidak ada perubahan skema tabel, view, procedure, function, atau trigger.
- Hash password user demo yang login (mis. `alex`, `budi`) sudah ditingkatkan
  ke Werkzeug secara transparan. User yang belum login masih SHA-256 dan akan
  di-rehash saat login berikutnya.
- Akun demo dan password lama tetap berlaku:
  - pemilik: `alex@gmail.com` / `miawmiaw`
  - customer: `budi@gmail.com` / `password123`

## 13. Batasan dan Rekomendasi Lanjutan

- JWT bersifat stateless; logout/ganti password belum mencabut token yang
  masih berlaku sampai masa exp habis. Untuk pencabutan segera, tambahkan
  token version/blocklist.
- Belum ada rate limiting/lockout untuk percobaan login (disarankan di
  reverse proxy atau Flask-Limiter).
- Wajib memakai HTTPS di production; jangan kirim Bearer token lewat HTTP.
- Set `APP_DEBUG=false` di production agar stack trace tidak terekspos.
- Kredensial demo sebaiknya diganti sebelum deployment nyata.
