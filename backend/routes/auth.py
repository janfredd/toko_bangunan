"""Route autentikasi."""

from flask import Blueprint

from controllers import auth_controller
from security import token_required

bp = Blueprint("auth", __name__)


@bp.route('/api/auth/register', methods=['POST'])
def register():
    return auth_controller.register()


@bp.route('/api/auth/login', methods=['POST'])
def login():
    return auth_controller.login()


@bp.route('/api/auth/change-password', methods=['POST'])
@token_required
def change_password():
    return auth_controller.change_password()
