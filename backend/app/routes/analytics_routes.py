from flask import Blueprint

from app.middleware.error_handler import response
from app.middleware.role_middleware import require_roles
from app.services.analytics_service import AnalyticsService

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.get("")
@require_roles("ADMIN")
def analytics():
    return response(True, "Analytics", AnalyticsService().analytics())
