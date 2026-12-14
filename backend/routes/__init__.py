"""Blueprint route API."""

from .auth import bp as auth_bp
from .health import bp as health_bp
from .orders import bp as orders_bp
from .products import bp as products_bp
from .reports import bp as reports_bp
from .users import bp as users_bp

ALL_BLUEPRINTS = (
    health_bp,
    auth_bp,
    users_bp,
    products_bp,
    orders_bp,
    reports_bp,
)
