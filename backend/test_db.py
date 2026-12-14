from db import call_procedure

# Test 1: Cek koneksi
result, _ = call_procedure('sp_count_users', [])
print("Total users:", result[0]['total'])

# Test 2: Cek produk aktif
products, _ = call_procedure('sp_get_all_produk', [])
print("Contoh produk:")
for p in products[:3]:
    print(f"  - {p['nama_produk']} (Rp {p['harga']})")

# Test 3: Cek produk by id
if products:
    detail, _ = call_procedure('sp_get_produk_by_id', [products[0]['id']])
    print(f"\nDetail produk pertama: {detail[0]['nama_produk'] if detail else 'tidak ditemukan'}")

# Test 4: Total produk via procedure
print(f"\nTotal produk via procedure: {len(products)}")
