"""Controller untuk autentikasi: register, login, dan ganti password."""

import mysql.connector

from db import call_procedure
from security import (
    create_access_token,
    current_user,
    hash_password,
    password_needs_rehash,
    verify_password,
)
from schemas.auth_schema import (
    validasi_change_password,
    validasi_login,
    validasi_register,
)

from .common import body, catat_audit, hasil_sukses, profil_publik, response


def execute_insert_user(nama, email, password_hash, no_telepon, alamat):
    _, out = call_procedure(
        'sp_insert_user',
        [nama, email, password_hash, no_telepon, alamat],
        out_count=2,
    )
    return out[0], out[1]


def execute_update_password(user_id, password_hash):
    _, out = call_procedure(
        'sp_update_user_password',
        [user_id, password_hash],
        out_count=1,
    )
    return out[0]


def register():
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    data, error = validasi_register(d)
    if error:
        return response(message=error, status=400)

    email = data["email"]

    # Role selalu customer. Nilai role dari body sengaja diabaikan.
    existing, _ = call_procedure('sp_get_user_by_email', [email])
    if existing:
        return response(message="Email sudah terdaftar", status=400)

    try:
        user_id, result = execute_insert_user(
            data["nama_lengkap"],
            email,
            hash_password(data["password"]),
            data["no_telepon"],
            data["alamat"],
        )
    except mysql.connector.IntegrityError:
        return response(message="Email sudah terdaftar", status=400)

    if not hasil_sukses(result):
        if "sudah terdaftar" in str(result).lower():
            return response(message="Email sudah terdaftar", status=400)
        return response(message="Server error", status=500)

    catat_audit(
        "users", "INSERT", user_id,
        data_baru={"id": user_id, "email": email, "role": "customer"},
        diubah_oleh=email,
    )
    return response(
        data={"id": user_id, "email": email, "role": "customer"},
        message="SUKSES: User id=%s" % user_id,
        status=201,
    )


def login():
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    data, error = validasi_login(d)
    if error:
        return response(message=error, status=401)

    users, _ = call_procedure('sp_get_user_by_email', [data["email"]])
    user = next(iter(users), None)

    if not user or not verify_password(data["password"], user["password"]):
        return response(message="Email atau password salah", status=401)

    if password_needs_rehash(user["password"]):
        result = execute_update_password(user["id"], hash_password(data["password"]))
        if not hasil_sukses(result):
            return response(message="Server error", status=500)

    token, expires_in = create_access_token(user)
    hasil = profil_publik(user)
    hasil["access_token"] = token
    hasil["token_type"] = "Bearer"
    hasil["expires_in"] = expires_in

    return response(data=hasil, message="Login berhasil", status=200)


def change_password():
    d = body()
    if d is None:
        return response(message="Body harus berupa JSON", status=400)

    data, error = validasi_change_password(d)
    if error:
        return response(message=error, status=400)

    # user_id selalu dari token, tidak dari body.
    user_id = current_user()["id"]
    rows, _ = call_procedure('sp_get_user_password_by_id', [user_id])
    user = next(iter(rows), None)
    if not user or not verify_password(data["password_lama"], user["password"]):
        return response(message="Password lama salah", status=400)

    result = execute_update_password(user_id, hash_password(data["password_baru"]))
    if not hasil_sukses(result):
        return response(message="Server error", status=500)

    catat_audit(
        "users", "UPDATE", user_id,
        data_baru={"id": user_id, "field": "password"},
    )
    return response(message="SUKSES: Password berhasil diubah", status=200)
