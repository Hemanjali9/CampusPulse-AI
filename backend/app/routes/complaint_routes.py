from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from werkzeug.utils import secure_filename

from app.middleware.error_handler import response
from app.middleware.role_middleware import require_roles
from app.schemas.complaint_schema import CreateComplaintSchema
from app.services.complaint_service import ComplaintService
from app.utils.helpers import serialize
from app.utils.constants import CATEGORIES
from app.utils.security import validate_upload

complaint_bp = Blueprint("complaints", __name__, url_prefix="/api/complaints")


@complaint_bp.post("")
@require_roles("STUDENT")
def create_complaint():
    data = CreateComplaintSchema.model_validate(request.get_json(silent=True) or {})
    try:
        category = data.category_normalized()
    except ValueError as exc:
        return response(False, str(exc), None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    payload = data.model_dump()
    payload["category"] = category
    complaint = ComplaintService().create(get_jwt_identity(), payload)
    return response(True, "Complaint created successfully",
                    {"complaint": serialize(complaint)}, status=201)


@complaint_bp.get("/<complaint_id>")
@require_roles("STUDENT", "STAFF", "ADMIN")
def get_complaint(complaint_id):
    complaint = ComplaintService().get(complaint_id)
    if not complaint:
        return response(False, "Complaint not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    role = __import__("flask").g.current_role
    if role == "STUDENT" and complaint["student_id"] != get_jwt_identity():
        return response(False, "Unauthorized complaint access", None,
                        {"code": "FORBIDDEN", "details": []}, 403)
    if role == "STAFF" and complaint.get("assigned_staff") != get_jwt_identity():
        return response(False, "Unauthorized complaint access", None,
                        {"code": "FORBIDDEN", "details": []}, 403)
    return response(True, "Complaint details", {"complaint": serialize(complaint)})


@complaint_bp.get("")
@require_roles("STUDENT", "STAFF", "ADMIN")
def list_complaints():
    role = __import__("flask").g.current_role
    identity = get_jwt_identity()
    args = request.args
    filters = {}
    if role == "STUDENT":
        filters["student_id"] = identity
    elif role == "STAFF":
        filters["assigned_staff"] = identity
    if args.get("status"):
        filters["status"] = args["status"].upper()
    if args.get("category"):
        filters["category"] = args["category"].upper()
    complaints = ComplaintService().list(**filters)
    return response(True, "Complaints", {"complaints": serialize(complaints)})


@complaint_bp.get("/<complaint_id>/history")
@require_roles("STUDENT", "STAFF", "ADMIN")
def history(complaint_id):
    complaint = ComplaintService().get(complaint_id)
    if not complaint:
        return response(False, "Complaint not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    role = __import__("flask").g.current_role
    if role == "STUDENT" and complaint["student_id"] != get_jwt_identity():
        return response(False, "Forbidden", None, {"code": "FORBIDDEN", "details": []}, 403)
    return response(True, "Complaint history", {"history": serialize(complaint["history"])})


@complaint_bp.post("/<complaint_id>/reopen")
@require_roles("STUDENT")
def reopen(complaint_id):
    complaint = ComplaintService().get(complaint_id)
    if not complaint or complaint["student_id"] != get_jwt_identity():
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    body = request.get_json(silent=True) or {}
    try:
        reopened = ComplaintService().reopen(complaint_id, get_jwt_identity(),
                                              body.get("reason", "Student reopened complaint"))
    except ValueError as exc:
        return response(False, str(exc), None,
                        {"code": "INVALID_STATE", "details": []}, 409)
    return response(True, "Complaint reopened", {"complaint": serialize(reopened)})


@complaint_bp.post("/<complaint_id>/attachments")
@require_roles("STUDENT")
def attachments(complaint_id):
    complaint = ComplaintService().get(complaint_id)
    if not complaint or complaint["student_id"] != get_jwt_identity():
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    file = request.files.get("file")
    try:
        safe_name = validate_upload(file, "attachment")
    except ValueError as exc:
        messages = {
            "FILE_REQUIRED": "Attachment file is required",
            "INVALID_FILE_NAME": "Invalid attachment filename",
            "INVALID_FILE_EXTENSION": "Attachment file extension is not allowed",
            "INVALID_FILE_TYPE": "Attachment MIME type is not allowed",
            "EMPTY_FILE": "Attachment file is empty",
            "FILE_TOO_LARGE": "Attachment exceeds the maximum allowed size",
        }
        code = str(exc)
        return response(False, messages.get(code, "Invalid attachment"), None,
                        {"code": code, "details": []}, 422)
    complaint["image_references"].append(safe_name)
    ComplaintService().complaints.update(complaint_id, complaint)
    return response(True, "Attachment reference added",
                    {"filename": safe_name}, status=201)


@complaint_bp.get("/<complaint_id>/ai-analysis")
@require_roles("STUDENT", "STAFF", "ADMIN")
def ai_analysis(complaint_id):
    complaint = ComplaintService().get(complaint_id)
    if not complaint:
        return response(False, "Complaint not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    role = __import__("flask").g.current_role
    if role == "STUDENT" and complaint["student_id"] != get_jwt_identity():
        return response(False, "Forbidden", None, {"code": "FORBIDDEN", "details": []}, 403)
    return response(True, "AI analysis", {"ai_analysis": serialize(complaint.get("ai_analysis"))})
