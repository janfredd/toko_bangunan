"""Route produk."""

from flask import Blueprint

from controllers import product_controller
from security import role_required

bp = Blueprint("products", __name__)


@bp.route('/api/products', methods=['GET'])
def list_products():
    return product_controller.list_products()


@bp.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    return product_controller.get_product(product_id)


@bp.route('/api/products', methods=['POST'])
@role_required('pemilik')
def add_product():
    return product_controller.add_product()


@bp.route('/api/products/<int:product_id>', methods=['PUT'])
@role_required('pemilik')
def update_product(product_id):
    return product_controller.update_product(product_id)


@bp.route('/api/products/<int:product_id>', methods=['DELETE'])
@role_required('pemilik')
def delete_product(product_id):
    return product_controller.delete_product(product_id)
