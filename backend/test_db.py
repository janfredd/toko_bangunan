from db import execute_query

# Test 1: Cek koneksi
result = execute_query("SELECT COUNT(*) AS total FROM users")
print("Total users:", result[0]['total'])

# Test 2: Cek view
result = execute_query("SELECT * FROM v_products_active LIMIT 3")
print("Contoh produk:")
for p in result:
    print(f"  - {p['nama_produk']} (Rp {p['harga']})")

# Test 3: Cek procedure
from db import call_procedure
results, _ = call_procedure('sp_get_all_produk', [])
print(f"\nTotal produk via procedure: {len(results)}")