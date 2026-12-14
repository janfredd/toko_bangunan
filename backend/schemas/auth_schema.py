"""Validasi input untuk endpoint autentikasi."""

import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 8


def validasi_email(email):
    return bool(email) and len(email) <= 100 and bool(EMAIL_RE.match(email))


def validasi_register(data):
    nama = str(data.get('nama_lengkap') or '').strip()
    email = str(data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    no_telepon = str(data.get('no_telepon') or '').strip()
    alamat = str(data.get('alamat') or '').strip()

    if not nama or len(nama) > 100:
        return None, "nama_lengkap wajib diisi (maksimal 100 karakter)"
    if not validasi_email(email):
        return None, "Email tidak valid"
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        return None, "Password minimal %s karakter" % MIN_PASSWORD_LENGTH
    if len(no_telepon) > 20:
        return None, "no_telepon maksimal 20 karakter"

    return {
        "nama_lengkap": nama,
        "email": email,
        "password": password,
        "no_telepon": no_telepon,
        "alamat": alamat,
    }, None


def validasi_login(data):
    email = str(data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    if not validasi_email(email) or not isinstance(password, str) or not password:
        return None, "Email atau password salah"

    return {"email": email, "password": password}, None


def validasi_change_password(data):
    password_lama = data.get('password_lama') or ''
    password_baru = data.get('password_baru') or ''

    if not isinstance(password_lama, str) or not password_lama:
        return None, "password_lama wajib diisi"
    if not isinstance(password_baru, str) or len(password_baru) < MIN_PASSWORD_LENGTH:
        return None, "Password baru minimal %s karakter" % MIN_PASSWORD_LENGTH
    if password_lama == password_baru:
        return None, "Password baru harus berbeda dari password lama"

    return {
        "password_lama": password_lama,
        "password_baru": password_baru,
    }, None
