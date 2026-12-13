# ERD Toko Bangunan

Database: `toko_bangunan_v2`

```mermaid
erDiagram
    USERS ||--o{ ORDERS : "membuat"
    ORDERS ||--|{ ORDER_DETAILS : "berisi"
    PRODUCTS ||--o{ ORDER_DETAILS : "dipesan"

    USERS {
        int id PK
        varchar nama_lengkap
        varchar email UK
        varchar password
        enum role
        varchar no_telepon
        text alamat
        timestamp created_at
    }

    PRODUCTS {
        int id PK
        varchar nama_produk
        text deskripsi
        decimal harga
        int stok
        varchar satuan
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    ORDERS {
        int id PK
        int user_id FK
        datetime tanggal_pesanan
        decimal total_harga
        enum status_pesanan
        text alamat_pengiriman
    }

    ORDER_DETAILS {
        int id PK
        int order_id FK
        int product_id FK
        int jumlah
        decimal harga_satuan
        decimal subtotal
    }

    AUDIT_LOGS {
        int id PK
        varchar nama_tabel
        enum aksi
        int record_id
        json data_lama
        json data_baru
        varchar diubah_oleh
        timestamp waktu
    }
```

Keterangan relasi:

- Satu `users` bisa punya banyak `orders` (`orders.user_id`).
- Satu `orders` punya banyak `order_details` (`order_details.order_id`).
- Satu `products` bisa muncul di banyak `order_details` (`order_details.product_id`).
- `audit_logs` berdiri sendiri. Isinya jejak perubahan tabel yang dicatat trigger, ditandai lewat kolom `nama_tabel` dan `record_id`.

## Cara Melihat Diagram

### VS Code (paling cepat)

1. Install extension **Markdown Preview Mermaid Support**.
2. Buka file `docs/ERD.md`.
3. Tekan `Ctrl + Shift + V`.

### dbdiagram.io

1. Buka https://dbdiagram.io/d.
2. Salin isi file `docs/erd.dbml` ke panel kiri.
3. Diagram langsung tampil dan bisa di-export ke PNG.

### MySQL Workbench / DBeaver (opsional)

- MySQL Workbench: `Database -> Reverse Engineer` (`Ctrl + R`), konek ke `127.0.0.1:3306` memakai user `admin_toko`, pilih schema `toko_bangunan_v2`.
- DBeaver: buat koneksi MySQL, buka schema `toko_bangunan_v2`, klik kanan database lalu **View Diagram**.

### Adminer bawaan Laragon

Buka menu Laragon -> Database, atau akses Adminer dari Laragon. Adminer bisa melihat tabel dan relasi, tetapi tidak menggambar ERD otomatis.
