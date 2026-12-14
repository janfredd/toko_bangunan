"""Controller untuk endpoint profil pengguna."""

from db import call_procedure
from security import current_user

from .common import catat_audit, response, status_dari_pesan


def get_user(user_id):
    user = current_user()
    if user["role"] != "pemilik" and user["id"] != user_id:
        return response(message="Akses ditolak", status=403)

    results, _ = call_procedure('sp_get_user_profile', [user_id])
    data = next(iter(results), None)
    if data is None:
        return response(message="User tidak ditemukan", status=404)
    return response(data=data)


def delete_user(user_id):
    _, out = call_procedure('sp_hapus_user', [user_id], out_count=1)
    status = status_dari_pesan(out[0], sukses=200)
    if status == 200:
        catat_audit("users", "DELETE", user_id,
                    data_baru={"id": user_id})
    return response(message=out[0], status=status)