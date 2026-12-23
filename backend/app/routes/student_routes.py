from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.middleware.error_handler import response
from app.middleware.role_middleware import require_roles
from app.services.auth_service import AuthService
from app.services.complaint_service import ComplaintService
from app.services.notification_service import NotificationService
from app.services.feedback_service import FeedbackService
from app.schemas.user_schema import UpdateProfileSchema
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import serialize

student_bp = Blueprint("student", __name__, url_prefix="/api/students")


@student_bp.get("/profile")
@require_roles("STUDENT")
def profile():
    user = RepositoryFactory.users().get(get_jwt_identity())
    return response(True, "Student profile", {"user": serialize(AuthService().public_user(user))})


@student_bp.patch("/profile")
@require_roles("STUDENT")
def update_profile():
    data = UpdateProfileSchema.model_validate(request.get_json(silent=True) or {})
    user = RepositoryFactory.users().update(get_jwt_identity(), data.model_dump(exclude_none=True))
    return response(True, "Profile updated", {"user": serialize(AuthService().public_user(user))})


@student_bp.get("/complaints")
@require_roles("STUDENT")
def complaints():
    return response(True, "Student complaints",
                    {"complaints": serialize(ComplaintService().list(student_id=get_jwt_identity()))})


@student_bp.get("/dashboard")
@require_roles("STUDENT")
def dashboard():
    service = ComplaintService()
    complaints = service.list(student_id=get_jwt_identity())
    return response(True, "Student dashboard", {
        "total": len(complaints),
        "pending": sum(c["status"] not in {"RESOLVED", "CLOSED", "REJECTED"} for c in complaints),
        "resolved": sum(c["status"] in {"RESOLVED", "CLOSED"} for c in complaints),
    })


@student_bp.get("/notifications")
@require_roles("STUDENT")
def notifications():
    return response(True, "Notifications",
                    {"notifications": serialize(NotificationService().list_for_user(get_jwt_identity()))})


@student_bp.post("/complaints/<complaint_id>/feedback")
@require_roles("STUDENT")
def feedback(complaint_id):
    body = request.get_json(silent=True) or {}
    rating = body.get("rating")
    comment = body.get("comment")
    try:
        FeedbackService().validate(rating, comment)
        complaint = ComplaintService().add_feedback(complaint_id, get_jwt_identity(), rating, comment)
    except ValueError as exc:
        return response(False, str(exc), None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    if complaint is None:
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    return response(True, "Feedback submitted", {"complaint": serialize(complaint)})


@student_bp.post("/complaints/<complaint_id>/confirm-resolution")
@require_roles("STUDENT")
def confirm_resolution(complaint_id):
    try:
        complaint = ComplaintService().confirm_resolution(complaint_id, get_jwt_identity())
    except ValueError as exc:
        return response(False, str(exc), None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    if complaint is None:
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    return response(True, "Resolution confirmed", {"complaint": serialize(complaint)})
