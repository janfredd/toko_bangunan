"""Keamanan aplikasi: hashing password, JWT, dan decorator RBAC.

Modul ini sengaja tidak menyimpan secret atau kredensial apa pun. Semua
konfigurasi rahasia dibaca dari environment (.env) saat runtime.
"""

import hashlib
import hmac
import os
import re
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from db import execute_query

VALID_ROLES = ("pemilik", "customer")
LEGACY_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
DEFAULT_TOKEN_EXPIRES = 3600


def _error(message, status):
    return jsonify({
        "status": status,
        "message": message,
        "data": None
    }), status


def get_jwt_secret():
    secret = os.getenv("JWT_SECRET_KEY", "").strip()
    if not secret:
        raise RuntimeError(
            "JWT_SECRET_KEY belum diatur. Isi variabel tersebut di .env."
        )
    return secret


def get_token_expires():
    raw = os.getenv("JWT_ACCESS_TOKEN_EXPIRES", str(DEFAULT_TOKEN_EXPIRES))
    try:
        seconds = int(raw)
    except (TypeError, ValueError):
        seconds = DEFAULT_TOKEN_EXPIRES
    if seconds <= 0:
        seconds = DEFAULT_TOKEN_EXPIRES
    return seconds


# =========================================
# PASSWORD HASHING
# =========================================
def hash_password(password):
    return generate_password_hash(password)


def is_legacy_hash(stored_hash):
    return bool(stored_hash) and bool(LEGACY_SHA256_RE.match(stored_hash))


def verify_password(password, stored_hash):
    if not stored_hash:
        return False
    if is_legacy_hash(stored_hash):
        legacy = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return hmac.compare_digest(legacy, stored_hash.lower())
    try:
        return check_password_hash(stored_hash, password)
    except (ValueError, TypeError):
        return False


def password_needs_rehash(stored_hash):
    return is_legacy_hash(stored_hash)


# =========================================
# JWT
# =========================================
def create_access_token(user):
    now = datetime.now(timezone.utc)
    expires_in = get_token_expires()
    payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "email": user.get("email"),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(seconds=expires_in),
    }
    token = jwt.encode(payload, get_jwt_secret(), algorithm="HS256")
    return token, expires_in


def decode_access_token(token):
    return jwt.decode(
        token,
        get_jwt_secret(),
        algorithms=["HS256"],
        options={"require": ["exp", "sub"]},
    )


def _get_bearer_token():
    header = request.headers.get("Authorization", "").strip()
    if not header:
        return None, _error("Token autentikasi diperlukan", 401)

    parts = header.split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        return None, _error("Format Authorization harus 'Bearer <token>'", 401)

    return parts[1].strip(), None


def _load_user_from_token(token):
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        return None, _error("Token sudah kedaluwarsa", 401)
    except jwt.InvalidTokenError:
        return None, _error("Token tidak valid", 401)

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        return None, _error("Token tidak valid", 401)

    token_role = payload.get("role")
    if token_role not in VALID_ROLES:
        return None, _error("Token tidak valid", 401)

    rows = execute_query(
        "SELECT id, nama_lengkap, email, role, no_telepon, alamat "
        "FROM users WHERE id = %s",
        (user_id,),
    )
    if not rows:
        return None, _error("Pengguna tidak ditemukan atau token tidak valid", 401)

    user = rows[0]
    if user["role"] != token_role:
        return None, _error("Role pengguna berubah, silakan login ulang", 401)

    return user, None


def authenticate_request():
    """Validasi token pada request aktif dan kembalikan (user, error)."""
    token, err = _get_bearer_token()
    if err is not None:
        return None, err
    return _load_user_from_token(token)


def current_user():
    return getattr(g, "current_user", None)


# =========================================
# DECORATOR RBAC
# =========================================
def token_required(fn):
    """Wajib login. Identitas diambil dari JWT, bukan dari body/URL."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user, err = authenticate_request()
        if err is not None:
            return err
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def role_required(*roles):
    """Wajib login dan hanya boleh diakses role tertentu."""
    allowed = {role for role in roles if role in VALID_ROLES}

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user, err = authenticate_request()
            if err is not None:
                return err
            if user["role"] not in allowed:
                return _error("Akses ditolak untuk role ini", 403)
            g.current_user = user
            return fn(*args, **kwargs)

        return wrapper

    return decorator
