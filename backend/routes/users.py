"""Route pengguna."""

from flask import Blueprint

from backend.controllers import product_controller
from controllers import user_controller
from security import role_required, token_required

bp = Blueprint("users", __name__)


@bp.route('/api/users/<int:user_id>', methods=['GET'])
@token_required
def get_user(user_id):
    return user_controller.get_user(user_id)


@bp.route('/api/users/<int:user_id>', methods=['DELETE'])
@role_required('pemilik')
def delete_user(user_id):
    return user_controller.delete_user(user_id)

