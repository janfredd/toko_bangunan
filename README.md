# Toko Bangunan API

API dan database untuk toko bangunan. Backend memakai **Flask** dan **MySQL 8**, semua operasi data utama dibungkus stored procedure, function, view, dan trigger.

## Struktur Project

```
toko_bangunan/
├── backend/
│   ├── app.py              # route API
│   ├── db.py               # koneksi dan pemanggilan procedure
│   ├── setup_db.py         # migrasi database dari file SQL
│   ├── .env                # konfigurasi lokal (jangan di-commit)
│   ├── requirements.txt
│   └── database/
│       ├── 00_create_database.sql
│       ├── base.sql
│       ├── audit_logs.sql
│       ├── seed.sql
│       ├── user_privilege.sql
│       ├── auth/
│       ├── functions/
│       ├── procedure/
│       ├── triggers/
│       └── views/
└── docs/postman/
    ├── toko-bangunan.postman_collection.json
    └── toko-bangunan-local.postman_environment.json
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

Periksa `.env`. Nilai user, password, dan nama database tidak boleh kosong.

```
APP_HOST=127.0.0.1
APP_PORT=3000

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=admin_toko
DB_PASSWORD="AdminToko#2026"
DB_NAME=toko_bangunan_v2
```

`DB_USER` tidak boleh `root`. API memakai user aplikasi `admin_toko`. Kredensial admin MySQL hanya diminta saat setup dan tidak disimpan di `.env`.

Jalankan migrasi:

```bash
python setup_db.py
```

Script akan menanyakan user admin MySQL (default `root`) dan passwordnya secara langsung. Kalau admin MySQL belum punya password, script meminta password baru supaya tidak kosong.

Script ini akan:

1. Drop dan membuat ulang `toko_bangunan_v2`
2. Membuat tabel, view, function, procedure, dan trigger
3. Mengisi data contoh (user, produk, pesanan, audit log)
4. Membuat user `admin_toko`, `kasir_toko`, dan `customer_app`
5. Memastikan akun admin MySQL punya password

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

Password user disimpan sebagai hash SHA-256 di database.

## Endpoint

| Method | Endpoint                              | Keterangan                          |
|--------|---------------------------------------|-------------------------------------|
| GET    | `/api/health`                         | Cek status API                      |
| POST   | `/api/auth/register`                  | Daftar customer                     |
| POST   | `/api/auth/login`                     | Login, mengembalikan profil user    |
| POST   | `/api/auth/change-password`           | Ganti password                      |
| GET    | `/api/users/<id>`                     | Profil user                         |
| GET    | `/api/products`                       | Daftar produk aktif                 |
| GET    | `/api/products/<id>`                  | Detail produk                       |
| POST   | `/api/products`                       | Tambah produk                       |
| PUT    | `/api/products/<id>`                  | Update produk                       |
| DELETE | `/api/products/<id>`                  | Hapus / nonaktifkan produk          |
| POST   | `/api/orders`                         | Buat pesanan (item dalam JSON)      |
| GET    | `/api/orders`                         | Semua pesanan                       |
| GET    | `/api/orders/user/<id>`               | Pesanan milik user                  |
| GET    | `/api/orders/<id>/detail`             | Detail item pesanan                 |
| PUT    | `/api/orders/<id>/status`             | Ubah status pesanan                 |
| POST   | `/api/orders/<id>/cancel`             | Batalkan pesanan, stok dikembalikan |
| GET    | `/api/reports/total?start=&end=`      | Total penjualan selesai             |
| GET    | `/api/reports/sales?start=&end=`      | Rekap penjualan per hari            |
| GET    | `/api/reports/top-products?limit=5`   | Produk terlaris                     |
| GET    | `/api/audit-logs`                     | 100 audit log terakhir              |

Contoh body buat pesanan:

```json
{
  "user_id": 2,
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
   Script test pada request login akan mengisi variable `userId` dan `role`.
5. Jalankan request lain. **Buat Pesanan** otomatis mengisi variable `orderId`.

`baseUrl` environment sudah diarahkan ke `http://localhost:3000/api`.

## Objek SQL

- Function: `fn_cek_stok`, `fn_hitung_total_pesanan`, `fn_total_penjualan`
- Procedure: `sp_register`, `sp_login`, `sp_login_api`, `sp_change_password`, `sp_get_user_profile`, `sp_get_all_produk`, `sp_get_produk_by_id`, `sp_tambah_produk`, `sp_update_produk`, `sp_hapus_produk`, `sp_buat_pesanan`, `sp_batalkan_pesanan`, `sp_update_status_pesanan`, `sp_get_pesanan_user`, `sp_get_semua_pesanan`, `sp_get_detail_pesanan`, `sp_get_laporan_penjualan_harian`, `sp_get_total_penjualan`, `sp_get_produk_terlaris`, `sp_get_audit_logs`
- View: `v_users`, `v_user_profile`, `v_products`, `v_products_active`, `v_stok_produk`, `v_produk_stok_rendah`, `v_orders`, `v_order_details`, `v_pesanan_user`, `v_semua_pesanan`, `v_nota_pesanan`, `v_laporan_penjualan_harian`, `v_produk_terlaris`, `v_audit_logs`
- Trigger: log otomatis ke `audit_logs` untuk insert/update/delete pada `orders`, dan hitung ulang `total_harga` saat `order_details` berubah
- Role database: `admin_toko`, `kasir_toko`, `customer_app`

## ERD

Diagram relasi tabel ada di `docs/ERD.md` (format Mermaid) dan `docs/erd.dbml` (bisa dibuka di https://dbdiagram.io/d). Buka `docs/ERD.md` di VS Code lalu tekan `Ctrl + Shift + V` untuk melihat diagramnya.

## Catatan

- Pesanan memakai transaksi dan `SELECT ... FOR UPDATE` supaya stok tidak bentrok saat ada dua pesanan bersamaan.
- Pembatalan pesanan mengembalikan stok lewat cursor dan hanya boleh untuk pesanan yang belum selesai/dikirim.
- `setup_db.py` bersifat **reset**. Semua data lama di `toko_bangunan_v2` akan hilang.
- File `.env` tidak ikut di-commit. Gunakan `.env.example` sebagai template.
