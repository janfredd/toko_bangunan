"""Route laporan dan audit log."""

from flask import Blueprint

from controllers import report_controller
from security import role_required

bp = Blueprint("reports", __name__)


@bp.route('/api/audit-logs', methods=['GET'])
@role_required('pemilik')
def get_audit_logs():
    return report_controller.get_audit_logs()


@bp.route('/api/reports/sales', methods=['GET'])
@role_required('pemilik')
def sales_report():
    return report_controller.sales_report()


@bp.route('/api/reports/total', methods=['GET'])
@role_required('pemilik')
def total_sales():
    return report_controller.total_sales()


@bp.route('/api/reports/top-products', methods=['GET'])
@role_required('pemilik')
def top_products():
    return report_controller.top_products()
