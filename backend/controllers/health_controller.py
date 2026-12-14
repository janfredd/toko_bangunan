"""Controller untuk endpoint health check."""

from .common import response


def index():
    return response(message="API toko bangunan")


def health():
    return response(message="API toko bangunan berjalan")
