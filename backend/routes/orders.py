"""Route pesanan."""

from flask import Blueprint

from controllers import order_controller
from security import role_required, token_required

bp = Blueprint("orders", __name__)


@bp.route('/api/orders', methods=['POST'])
@token_required
def create_order():
    return order_controller.create_order()


@bp.route('/api/orders/<int:order_id>/cancel', methods=['POST'])
@token_required
def cancel_order(order_id):
    return order_controller.cancel_order(order_id)


@bp.route('/api/orders/<int:order_id>/status', methods=['PUT'])
@role_required('pemilik')
def update_status(order_id):
    return order_controller.update_status(order_id)


@bp.route('/api/orders/user/<int:user_id>', methods=['GET'])
@token_required
def user_orders(user_id):
    return order_controller.user_orders(user_id)


@bp.route('/api/orders', methods=['GET'])
@role_required('pemilik')
def all_orders():
    return order_controller.all_orders()


@bp.route('/api/orders/<int:order_id>/detail', methods=['GET'])
@token_required
def order_detail(order_id):
    return order_controller.order_detail(order_id)
