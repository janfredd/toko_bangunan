# Toko Bangunan API

API dan database untuk toko bangunan. Backend memakai **Flask** dan **MySQL 8**, semua operasi data utama dibungkus stored procedure, function, view, dan trigger.

## Struktur Project

```
toko_bangunan/
├── backend/
│   ├── app.py              # route API + RBAC
│   ├── security.py         # JWT, hashing password, decorator RBAC
│   ├── db.py               # koneksi dan pemanggilan procedure
│   ├── setup_db.py         # migrasi database dari file SQL
│   ├── .env                # konfigurasi lokal (jangan di-commit)
│   ├── requirements.txt
│   ├── tests/
│   │   └── test_security.py
│   └── database/
│       ├── 00_create_database.sql
│       ├── base.sql
│       ├── audit_logs.sql
│       ├── seed.sql
│       ├── user_privilege.sql
│       ├── create_runtime_user.sql   # akun toko_api (dijalankan manual)
│       ├── auth/
│       ├── functions/
│       ├── procedure/
│       ├── triggers/
│       └── views/
├── docs/postman/
│   ├── toko-bangunan.postman_collection.json
│   └── toko-bangunan-local.postman_environment.json
└── SECURITY_IMPLEMENTATION.md
```

## Yang Dibutuhkan

- Python 3.11 atau lebih baru
- MySQL 8 (project ini memakai MySQL dari Laragon, port 3306)
- Postman Desktop

## Setup Database

Masuk ke folder backend, aktifkan virtual environment, lalu install dependency.

```bash
cd backend
venv\Scripts\activate
pip install -r requirements.txt
```

Salin `.env.example` menjadi `.env`, lalu isi nilainya. Jangan memakai user `root`
dan jangan menulis kredensial asli ke source code.

```
APP_HOST=127.0.0.1
APP_PORT=3000
APP_DEBUG=true

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=toko_api
DB_PASSWORD=password_kuat_anda
DB_NAME=toko_bangunan_v2

JWT_SECRET_KEY=secret_random_panjang
JWT_ACCESS_TOKEN_EXPIRES=3600
```

API memakai akun runtime `toko_api` dengan privilege minimum. Akun ini dibuat
manual (tidak dijalankan otomatis oleh setup):

```bash
mysql -u root -p < backend/database/create_runtime_user.sql
```

Ganti placeholder password di file SQL dengan password yang sama seperti
`DB_PASSWORD` di `.env`. Detail lengkap ada di `SECURITY_IMPLEMENTATION.md`.

Jalankan migrasi (hanya jika ingin membuat ulang database dari nol):

```bash
python setup_db.py
```

Script akan menanyakan user admin MySQL (default `root`) dan passwordnya secara
langsung. Kalau admin MySQL belum punya password, script meminta password baru
supaya tidak kosong.

Script ini akan:

1. Drop dan membuat ulang `toko_bangunan_v2`
2. Membuat tabel, view, function, procedure, dan trigger
3. Mengisi data contoh (user, produk, pesanan, audit log)
4. Membuat user `admin_toko`, `kasir_toko`, dan `customer_app`
5. Memastikan akun admin MySQL punya password

`setup_db.py` bersifat **reset** dan **tidak** membuat akun `toko_api`.
Jalankan `create_runtime_user.sql` secara manual setelahnya.

Setelah selesai, cek isi database (opsional):

```bash
mysql -u admin_toko -p toko_bangunan_v2 < database/test.sql
```

## Menjalankan API

```bash
python app.py
```

Server aktif di `http://localhost:3000`. Cek cepat:

```bash
curl http://localhost:3000/api/health
```

## Akun Demo

| Role     | Email            | Password     |
|----------|------------------|--------------|
| pemilik  | alex@gmail.com   | miawmiaw     |
| customer | budi@gmail.com   | password123  |
| customer | citra@gmail.com  | password123  |

Password baru disimpan sebagai hash Werkzeug. Hash SHA-256 lama (data demo)
tetap bisa login dan otomatis di-rehash ke Werkzeug saat login berhasil.

## Endpoint

Semua endpoint privat wajib memakai header `Authorization: Bearer <access_token>`.
Login mengembalikan `access_token` di dalam `data`.

| Method | Endpoint                              | Akses                              |
|--------|---------------------------------------|------------------------------------|
| GET    | `/api/health`                         | Publik                             |
| POST   | `/api/auth/register`                  | Publik (selalu role customer)      |
| POST   | `/api/auth/login`                     | Publik (customer & pemilik)        |
| POST   | `/api/auth/change-password`           | Login (akun sendiri)               |
| GET    | `/api/users/<id>`                     | Login (sendiri / pemilik semua)    |
| GET    | `/api/products`                       | Publik                             |
| GET    | `/api/products/<id>`                  | Publik                             |
| POST   | `/api/products`                       | Pemilik                            |
| PUT    | `/api/products/<id>`                  | Pemilik                            |
| DELETE | `/api/products/<id>`                  | Pemilik                            |
| POST   | `/api/orders`                         | Login (user dari token)            |
| GET    | `/api/orders`                         | Pemilik                            |
| GET    | `/api/orders/user/<id>`               | Login (sendiri / pemilik semua)    |
| GET    | `/api/orders/<id>/detail`             | Login (milik sendiri / pemilik)    |
| PUT    | `/api/orders/<id>/status`             | Pemilik                            |
| POST   | `/api/orders/<id>/cancel`             | Login (milik sendiri / pemilik)    |
| GET    | `/api/reports/total?start=&end=`      | Pemilik                            |
| GET    | `/api/reports/sales?start=&end=`      | Pemilik                            |
| GET    | `/api/reports/top-products?limit=5`   | Pemilik                            |
| GET    | `/api/audit-logs`                     | Pemilik                            |

Contoh body buat pesanan (`user_id` di body diabaikan; identitas dari token):

```json
{
  "items": [
    { "product_id": 1, "jumlah": 2 },
    { "product_id": 5, "jumlah": 20 }
  ]
}
```

## Testing di Postman Desktop

1. Buka Postman, klik **Import**.
2. Import dua file dari folder `docs/postman/`:
   - `toko-bangunan.postman_collection.json`
   - `toko-bangunan-local.postman_environment.json`
3. Pilih environment **Toko Bangunan Local** di kanan atas.
4. Jalankan request **Auth -> Login Customer** atau **Auth -> Login Pemilik**.
   Script test menyimpan `accessToken`, `customerToken`, `pemilikToken`,
   `userId`, dan `role` dari response login. Token tidak di-hardcode.
5. Jalankan request lain. Header `Authorization: Bearer {{accessToken}}`
   dikirim otomatis. **Buat Pesanan** mengisi variable `orderId`.
6. Folder **RBAC Test (Pemilik vs Customer)** menguji akses pemilik (200)
   dan penolakan customer (403), termasuk percobaan IDOR.

`baseUrl` environment sudah diarahkan ke `http://localhost:3000/api`.

## Objek SQL

- Function: `fn_cek_stok`, `fn_hitung_total_pesanan`, `fn_total_penjualan`
- Procedure: `sp_register`, `sp_login`, `sp_login_api`, `sp_change_password`, `sp_get_user_profile`, `sp_get_all_produk`, `sp_get_produk_by_id`, `sp_tambah_produk`, `sp_update_produk`, `sp_hapus_produk`, `sp_buat_pesanan`, `sp_batalkan_pesanan`, `sp_update_status_pesanan`, `sp_get_pesanan_user`, `sp_get_semua_pesanan`, `sp_get_detail_pesanan`, `sp_get_laporan_penjualan_harian`, `sp_get_total_penjualan`, `sp_get_produk_terlaris`, `sp_get_audit_logs`
- View: `v_users`, `v_user_profile`, `v_products`, `v_products_active`, `v_stok_produk`, `v_produk_stok_rendah`, `v_orders`, `v_order_details`, `v_pesanan_user`, `v_semua_pesanan`, `v_nota_pesanan`, `v_laporan_penjualan_harian`, `v_produk_terlaris`, `v_audit_logs`
- Trigger: log otomatis ke `audit_logs` untuk insert/update/delete pada `orders`, dan hitung ulang `total_harga` saat `order_details` berubah
- Role database: `admin_toko`, `kasir_toko`, `customer_app`, dan `toko_api`
  (runtime aplikasi, privilege minimum, dibuat manual)

## Testing Keamanan

```bash
cd backend
python -m unittest discover -s tests -v
```

Test mencakup login, token invalid/kedaluwarsa, RBAC pemilik/customer,
anti-IDOR, validasi input, dan pemastian password tidak bocor.
Dokumentasi lengkap: `SECURITY_IMPLEMENTATION.md`.

## ERD

Diagram relasi tabel ada di `docs/ERD.md` (format Mermaid) dan `docs/erd.dbml` (bisa dibuka di https://dbdiagram.io/d). Buka `docs/ERD.md` di VS Code lalu tekan `Ctrl + Shift + V` untuk melihat diagramnya.

## Catatan

- Pesanan memakai transaksi dan `SELECT ... FOR UPDATE` supaya stok tidak bentrok saat ada dua pesanan bersamaan.
- Pembatalan pesanan mengembalikan stok lewat cursor dan hanya boleh untuk pesanan yang belum selesai/dikirim.
- `setup_db.py` bersifat **reset**. Semua data lama di `toko_bangunan_v2` akan hilang.
- File `.env` tidak ikut di-commit. Gunakan `.env.example` sebagai template.
