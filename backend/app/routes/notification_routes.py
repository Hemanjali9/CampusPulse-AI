from flask import Blueprint
from flask_jwt_extended import get_jwt_identity

from app.middleware.error_handler import response
from app.middleware.role_middleware import require_roles
from app.services.notification_service import NotificationService
from app.utils.helpers import serialize

notification_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@notification_bp.get("")
@require_roles("STUDENT", "STAFF", "ADMIN")
def notifications():
    items = NotificationService().list_for_user(get_jwt_identity())
    return response(True, "Notifications", {"notifications": serialize(items)})


@notification_bp.patch("/read-all")
@require_roles("STUDENT", "STAFF", "ADMIN")
def read_all():
    count = NotificationService().mark_all_read(get_jwt_identity())
    return response(True, "All notifications marked read", {"updated": count})


@notification_bp.patch("/<notification_id>/read")
@require_roles("STUDENT", "STAFF", "ADMIN")
def mark_read(notification_id):
    item = NotificationService().mark_read(notification_id, get_jwt_identity())
    if not item:
        return response(False, "Notification not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    return response(True, "Notification marked read", {"notification": serialize(item)})
