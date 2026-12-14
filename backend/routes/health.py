"""Route health check."""

from flask import Blueprint

from controllers import health_controller

bp = Blueprint("health", __name__)


@bp.route('/api', methods=['GET'])
def index():
    return health_controller.index()


@bp.route('/api/health', methods=['GET'])
def health():
    return health_controller.health()
