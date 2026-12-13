"""Automated security tests (JWT, RBAC, IDOR, validasi input).

Jalankan dari folder backend:

    python -m unittest discover -s tests -v

Test membuat data uji sementara (customer + pesanan + produk) lalu
membersihkannya kembali. Database development tidak di-reset.
"""

import os
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone

import jwt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402
from db import execute_query, fetch_one  # noqa: E402
from security import get_jwt_secret  # noqa: E402

OWNER_EMAIL = "alex@gmail.com"
OWNER_PASSWORD = "miawmiaw"
CUSTOMER_EMAIL = "budi@gmail.com"
CUSTOMER_PASSWORD = "password123"
NEW_PASSWORD = "securitytest123"


def unique_email(prefix):
    return "%s_%s@example.test" % (prefix, int(time.time() * 1000))


class SecurityTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()

        cls.owner_token = cls.login(OWNER_EMAIL, OWNER_PASSWORD)
        assert cls.owner_token, "Login pemilik gagal, cek data demo"

        cls.customer_token = cls.login(CUSTOMER_EMAIL, CUSTOMER_PASSWORD)
        assert cls.customer_token, "Login customer gagal, cek data demo"
        cls.customer_id = cls.user_id_from_token(cls.customer_token)

        cls.test_email = unique_email("security")
        cls.test_password = "tempPass123"
        res = cls.client.post("/api/auth/register", json={
            "nama_lengkap": "Security Test",
            "email": cls.test_email,
            "password": cls.test_password,
            "no_telepon": "0800000000",
            "alamat": "Alamat test",
        })
        assert res.status_code == 201, res.get_json()
        cls.test_user_id = res.get_json()["data"]["id"]
        cls.test_token = cls.login(cls.test_email, cls.test_password)
        assert cls.test_token

        cls.product_price = cls.client.get("/api/products/1").get_json()["data"]["harga"]
        cls.created_products = []
        cls.secondary_emails = [cls.test_email]

    @classmethod
    def tearDownClass(cls):
        # Batalkan pesanan uji yang masih bisa dibatalkan agar stok kembali.
        rows = execute_query(
            "SELECT id FROM orders WHERE user_id = %s "
            "AND status_pesanan NOT IN ('Dibatalkan', 'Selesai', 'Dikirim')",
            (cls.test_user_id,),
        )
        for row in rows:
            cls.client.post(
                "/api/orders/%s/cancel" % row["id"],
                headers=cls.customer_headers(cls.test_token),
            )

        for product_id in cls.created_products:
            cls.client.delete(
                "/api/products/%s" % product_id,
                headers=cls.customer_headers(cls.owner_token),
            )

        try:
            execute_query(
                "DELETE FROM users WHERE id = %s", (cls.test_user_id,), fetch=False
            )
            for email in cls.secondary_emails:
                execute_query(
                    "DELETE FROM users WHERE email = %s", (email,), fetch=False
                )
            placeholders = ",".join(["%s"] * len(cls.secondary_emails))
            execute_query(
                "DELETE FROM audit_logs WHERE diubah_oleh IN (%s)" % placeholders,
                tuple(cls.secondary_emails),
                fetch=False,
            )
        except Exception:
            # Kalau akun runtime tidak punya DELETE, data uji dibiarkan.
            pass

    # -----------------------------------------------------
    # Helper
    # -----------------------------------------------------
    @classmethod
    def login(cls, email, password):
        res = cls.client.post("/api/auth/login", json={
            "email": email, "password": password
        })
        if res.status_code != 200:
            return None
        return res.get_json()["data"]["access_token"]

    @staticmethod
    def user_id_from_token(token):
        payload = jwt.decode(
            token, get_jwt_secret(), algorithms=["HS256"]
        )
        return int(payload["sub"])

    @staticmethod
    def customer_headers(token):
        return {"Authorization": "Bearer %s" % token}

    def assert_status(self, res, expected):
        self.assertEqual(
            res.status_code, expected,
            "status=%s body=%s" % (res.status_code, res.get_json())
        )

    # -----------------------------------------------------
    # A. AUTHENTICATION
    # -----------------------------------------------------
    def test_01_login_customer_and_pemilik(self):
        res = self.client.post("/api/auth/login", json={
            "email": CUSTOMER_EMAIL, "password": CUSTOMER_PASSWORD
        })
        self.assert_status(res, 200)
        data = res.get_json()["data"]
        self.assertEqual(data["role"], "customer")
        self.assertTrue(data["access_token"])
        self.assertNotIn("password", data)

        res = self.client.post("/api/auth/login", json={
            "email": OWNER_EMAIL, "password": OWNER_PASSWORD
        })
        self.assert_status(res, 200)
        self.assertEqual(res.get_json()["data"]["role"], "pemilik")

    def test_02_login_salah_ditolak(self):
        res = self.client.post("/api/auth/login", json={
            "email": CUSTOMER_EMAIL, "password": "salah-sekali"
        })
        self.assert_status(res, 401)

        res = self.client.post("/api/auth/login", json={
            "email": "tidak-ada@example.test", "password": "apa-saja"
        })
        self.assert_status(res, 401)

    def test_03_endpoint_privat_tanpa_token_401(self):
        for method, path in [
            ("get", "/api/orders"),
            ("get", "/api/orders/user/2"),
            ("get", "/api/audit-logs"),
            ("get", "/api/reports/total?start=2000-01-01&end=2100-12-31"),
            ("get", "/api/users/2"),
        ]:
            res = getattr(self.client, method)(path)
            self.assert_status(res, 401)

        res = self.client.post("/api/products", json={
            "nama_produk": "Tanpa Token", "harga": 1, "stok": 1
        })
        self.assert_status(res, 401)

    def test_04_token_tidak_valid_dan_kedaluwarsa_401(self):
        self.assert_status(
            self.client.get("/api/orders", headers={
                "Authorization": "Bearer bukan.token.valid"
            }), 401
        )
        self.assert_status(
            self.client.get("/api/orders", headers={
                "Authorization": "Basic abc"
            }), 401
        )

        expired = jwt.encode({
            "sub": str(self.customer_id),
            "role": "customer",
            "type": "access",
            "iat": datetime.now(timezone.utc) - timedelta(hours=2),
            "exp": datetime.now(timezone.utc) - timedelta(hours=1),
        }, get_jwt_secret(), algorithm="HS256")
        self.assert_status(
            self.client.get("/api/orders", headers={
                "Authorization": "Bearer %s" % expired
            }), 401
        )

    # -----------------------------------------------------
    # B. ROLE PEMILIK
    # -----------------------------------------------------
    def test_05_pemilik_akses_penuh(self):
        h = self.customer_headers(self.owner_token)
        self.assert_status(self.client.get("/api/orders", headers=h), 200)
        self.assert_status(
            self.client.get(
                "/api/orders/user/%s" % self.customer_id, headers=h
            ), 200
        )
        self.assert_status(
            self.client.get(
                "/api/reports/sales?start=2000-01-01&end=2100-12-31",
                headers=h,
            ), 200
        )
        self.assert_status(
            self.client.get(
                "/api/reports/total?start=2000-01-01&end=2100-12-31",
                headers=h,
            ), 200
        )
        self.assert_status(
            self.client.get("/api/reports/top-products?limit=5", headers=h), 200
        )
        self.assert_status(self.client.get("/api/audit-logs", headers=h), 200)

    def test_06_pemilik_crud_produk(self):
        h = self.customer_headers(self.owner_token)
        res = self.client.post("/api/products", json={
            "nama_produk": "Produk Uji Keamanan",
            "deskripsi": "Dibuat oleh automated test",
            "harga": 12345,
            "stok": 7,
            "satuan": "pcs",
        }, headers=h)
        self.assert_status(res, 201)

        product_id = fetch_one(
            "SELECT id FROM products WHERE nama_produk = %s "
            "ORDER BY id DESC LIMIT 1",
            ("Produk Uji Keamanan",),
        )["id"]
        self.created_products.append(product_id)

        res = self.client.put("/api/products/%s" % product_id, json={
            "nama_produk": "Produk Uji Keamanan Update",
            "deskripsi": "Setelah update",
            "harga": 15000,
            "stok": 9,
            "satuan": "pcs",
        }, headers=h)
        self.assert_status(res, 200)

        res = self.client.delete("/api/products/%s" % product_id, headers=h)
        self.assert_status(res, 200)
        self.created_products.remove(product_id)

    # -----------------------------------------------------
    # C. ROLE CUSTOMER + IDOR
    # -----------------------------------------------------
    def test_07_customer_hanya_baca_produk(self):
        self.assert_status(self.client.get("/api/products"), 200)
        self.assert_status(self.client.get("/api/products/1"), 200)

        h = self.customer_headers(self.customer_token)
        self.assert_status(self.client.post("/api/products", json={
            "nama_produk": "Dilarang", "harga": 1, "stok": 1
        }, headers=h), 403)
        self.assert_status(self.client.put("/api/products/1", json={
            "nama_produk": "Dilarang", "harga": 1, "stok": 1
        }, headers=h), 403)
        self.assert_status(
            self.client.delete("/api/products/1", headers=h), 403
        )

    def test_08_customer_pesanan_sendiri_dan_anti_idor(self):
        h = self.customer_headers(self.test_token)

        # user_id di body sengaja dipalsukan menjadi pemilik (id=1).
        res = self.client.post("/api/orders", json={
            "user_id": 1,
            "items": [
                {"product_id": 1, "jumlah": 2, "harga": 1, "subtotal": 1}
            ],
        }, headers=h)
        self.assert_status(res, 201)
        order_id = res.get_json()["data"]["order_id"]
        self.__class__.order_id = order_id

        pemilik_order = fetch_one(
            "SELECT user_id, total_harga FROM orders WHERE id = %s",
            (order_id,),
        )
        self.assertEqual(pemilik_order["user_id"], self.test_user_id)
        self.assertEqual(
            float(pemilik_order["total_harga"]),
            float(self.product_price) * 2,
            "Harga harus dihitung dari database, bukan body",
        )

        res = self.client.get("/api/orders/user/%s" % self.test_user_id, headers=h)
        self.assert_status(res, 200)

        detail = self.client.get(
            "/api/orders/%s/detail" % order_id, headers=h
        ).get_json()["data"]
        self.assertEqual(float(detail[0]["subtotal"]), float(self.product_price) * 2)

        # IDOR: akses pesanan/profil/user lain harus ditolak.
        self.assert_status(
            self.client.get("/api/orders/user/%s" % self.customer_id, headers=h),
            403,
        )
        self.assert_status(
            self.client.get("/api/orders/%s/detail" % order_id, headers=h), 200
        )
        self.assert_status(
            self.client.get("/api/orders/1/detail", headers=h), 404
        )
        self.assert_status(
            self.client.get("/api/users/%s" % self.customer_id, headers=h), 403
        )
        self.assert_status(
            self.client.get("/api/users/%s" % self.test_user_id, headers=h), 200
        )

    def test_09_customer_tidak_bisa_akses_laporan(self):
        h = self.customer_headers(self.test_token)
        self.assert_status(self.client.get("/api/orders", headers=h), 403)
        self.assert_status(self.client.get("/api/audit-logs", headers=h), 403)
        self.assert_status(
            self.client.get(
                "/api/reports/sales?start=2000-01-01&end=2100-12-31",
                headers=h,
            ), 403
        )
        self.assert_status(
            self.client.get(
                "/api/reports/total?start=2000-01-01&end=2100-12-31",
                headers=h,
            ), 403
        )
        self.assert_status(
            self.client.get("/api/reports/top-products", headers=h), 403
        )
        self.assert_status(
            self.client.put("/api/orders/%s/status" % self.order_id,
                            json={"status": "Diproses"}, headers=h), 403
        )

    def test_10_pembatalan_dan_status_pesanan(self):
        owner_h = self.customer_headers(self.owner_token)
        cust_h = self.customer_headers(self.test_token)

        # Pemilik boleh mengubah status.
        res = self.client.put(
            "/api/orders/%s/status" % self.order_id,
            json={"status": "Diproses"}, headers=owner_h,
        )
        self.assert_status(res, 200)

        # Customer tidak boleh membatalkan pesanan orang lain.
        self.assert_status(
            self.client.post("/api/orders/1/cancel", headers=cust_h), 404
        )

        # Customer boleh membatalkan pesanannya sendiri.
        self.assert_status(
            self.client.post("/api/orders/%s/cancel" % self.order_id, headers=cust_h),
            200,
        )

    # -----------------------------------------------------
    # Registrasi & role
    # -----------------------------------------------------
    def test_11_registrasi_tidak_bisa_jadi_pemilik(self):
        email = unique_email("escalate")
        self.secondary_emails.append(email)
        res = self.client.post("/api/auth/register", json={
            "nama_lengkap": "Escalate",
            "email": email,
            "password": "escalate123",
            "role": "pemilik",
        })
        self.assert_status(res, 201)
        self.assertEqual(res.get_json()["data"]["role"], "customer")

        token = self.login(email, "escalate123")
        payload = jwt.decode(token, get_jwt_secret(), algorithms=["HS256"])
        self.assertEqual(payload["role"], "customer")

    # -----------------------------------------------------
    # Ganti password
    # -----------------------------------------------------
    def test_12_ganti_password_milik_sendiri(self):
        h = self.customer_headers(self.test_token)

        res = self.client.post("/api/auth/change-password", json={
            "user_id": 1,  # sengaja mencoba akun pemilik, harus diabaikan
            "password_lama": self.test_password,
            "password_baru": NEW_PASSWORD,
        }, headers=h)
        self.assert_status(res, 200)

        # Password pemilik tidak boleh ikut berubah.
        self.assertTrue(self.login(OWNER_EMAIL, OWNER_PASSWORD))
        self.assertFalse(self.login(self.test_email, self.test_password))
        self.assertTrue(self.login(self.test_email, NEW_PASSWORD))

        res = self.client.post("/api/auth/change-password", json={
            "password_lama": NEW_PASSWORD,
            "password_baru": self.test_password,
        }, headers=h)
        self.assert_status(res, 200)

    def test_13_password_hash_aman_dan_tidak_terekspos(self):
        row = fetch_one(
            "SELECT password FROM users WHERE id = %s", (self.test_user_id,)
        )
        stored = row["password"]
        self.assertFalse(
            len(stored) == 64 and all(c in "0123456789abcdef" for c in stored.lower()),
            "Password tidak boleh disimpan sebagai SHA-256 tanpa salt",
        )
        self.assertTrue(
            stored.startswith("scrypt:") or stored.startswith("pbkdf2:"),
            "Password harus memakai hash Werkzeug",
        )

        res = self.client.post("/api/auth/login", json={
            "email": CUSTOMER_EMAIL, "password": CUSTOMER_PASSWORD
        })
        raw = res.get_data(as_text=True).lower()
        self.assertNotIn("password", res.get_json()["data"])
        self.assertNotIn("scrypt:", raw)
        self.assertNotIn("pbkdf2:", raw)

    # -----------------------------------------------------
    # Validasi input
    # -----------------------------------------------------
    def test_14_validasi_input(self):
        h = self.customer_headers(self.test_token)

        self.assert_status(
            self.client.post("/api/orders", json={"items": []}, headers=h), 400
        )
        self.assert_status(
            self.client.post("/api/orders", json={
                "items": [{"product_id": 1, "jumlah": 0}]
            }, headers=h), 400
        )
        self.assert_status(
            self.client.post("/api/orders", json={
                "items": [{"product_id": 999999, "jumlah": 1}]
            }, headers=h), 404
        )
        self.assert_status(
            self.client.post("/api/auth/register", json={
                "nama_lengkap": "Tanpa Email",
                "email": "bukan-email",
                "password": "rahasia123",
            }), 400
        )
        self.assert_status(
            self.client.post("/api/auth/register", json={
                "nama_lengkap": "Password Pendek",
                "email": unique_email("short"),
                "password": "123",
            }), 400
        )

    def test_15_produk_tidak_ditemukan_404(self):
        h = self.customer_headers(self.owner_token)
        self.assert_status(self.client.get("/api/products/999999"), 404)
        self.assert_status(self.client.put("/api/products/999999", json={
            "nama_produk": "X", "harga": 1, "stok": 1
        }, headers=h), 404)
        self.assert_status(
            self.client.delete("/api/products/999999", headers=h), 404
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
