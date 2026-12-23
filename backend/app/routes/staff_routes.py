from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity

from app.middleware.error_handler import response
from app.middleware.role_middleware import require_roles
from app.services.complaint_service import ComplaintService
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import serialize
from app.utils.security import validate_upload
from app.services.audit_service import AuditService

staff_bp = Blueprint("staff", __name__, url_prefix="/api/staff")


@staff_bp.get("/profile")
@require_roles("STAFF")
def profile():
    user = RepositoryFactory.users().get(get_jwt_identity())
    return response(True, "Staff profile", {"user": serialize({
        "id": user["id"], "full_name": user["full_name"], "email": user["email"],
        "role": user["role"], "department_id": user.get("department_id"),
        "designation": user.get("designation"), "status": user["status"],
    })})


@staff_bp.get("/assigned-complaints")
@require_roles("STAFF")
def assigned():
    complaints = ComplaintService().list(assigned_staff=get_jwt_identity())
    return response(True, "Assigned complaints", {"complaints": serialize(complaints)})


def authorized_complaint(complaint_id):
    complaint = ComplaintService().get(complaint_id)
    if not complaint:
        return None
    if complaint.get("assigned_staff") != get_jwt_identity():
        return None
    return complaint


@staff_bp.post("/complaints/<complaint_id>/accept")
@require_roles("STAFF")
def accept(complaint_id):
    if not authorized_complaint(complaint_id):
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "FORBIDDEN", "details": []}, 403)
    try:
        complaint = ComplaintService().change_status(complaint_id, "ACCEPTED",
                                                     get_jwt_identity(), "Assignment accepted")
    except ValueError as exc:
        return response(False, str(exc), None, {"code": "INVALID_STATE", "details": []}, 409)
    return response(True, "Assignment accepted", {"complaint": serialize(complaint)})


@staff_bp.post("/complaints/<complaint_id>/reject")
@require_roles("STAFF")
def reject(complaint_id):
    if not authorized_complaint(complaint_id):
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "FORBIDDEN", "details": []}, 403)
    reason = (request.get_json(silent=True) or {}).get("reason")
    if not reason:
        return response(False, "Rejection reason is required", None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    try:
        complaint = ComplaintService().change_status(complaint_id, "REJECTED",
                                                     get_jwt_identity(), reason)
    except ValueError as exc:
        return response(False, str(exc), None, {"code": "INVALID_STATE", "details": []}, 409)
    AuditService().record(get_jwt_identity(), "ASSIGNMENT_REJECTED", "COMPLAINT",
                          complaint_id, {"reason": reason})
    return response(True, "Assignment rejected", {"complaint": serialize(complaint)})


@staff_bp.patch("/complaints/<complaint_id>/status")
@require_roles("STAFF")
def status(complaint_id):
    if not authorized_complaint(complaint_id):
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "FORBIDDEN", "details": []}, 403)
    body = request.get_json(silent=True) or {}
    new_status = body.get("status")
    if not new_status:
        return response(False, "Status is required", None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    try:
        complaint = ComplaintService().change_status(complaint_id, new_status,
                                                     get_jwt_identity(), body.get("reason"))
    except ValueError as exc:
        return response(False, str(exc), None, {"code": "INVALID_STATE", "details": []}, 409)
    AuditService().record(get_jwt_identity(), "COMPLAINT_STATUS_CHANGED", "COMPLAINT",
                          complaint_id, {"status": new_status, "reason": body.get("reason")})
    return response(True, "Complaint status updated", {"complaint": serialize(complaint)})


@staff_bp.post("/complaints/<complaint_id>/resolution")
@require_roles("STAFF")
def resolution(complaint_id):
    complaint = authorized_complaint(complaint_id)
    if not complaint:
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "FORBIDDEN", "details": []}, 403)
    body = request.get_json(silent=True) or {}
    notes = body.get("resolution_notes")
    if not notes:
        return response(False, "Resolution details are required", None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    complaint["resolution_notes"] = notes
    ComplaintService().complaints.update(complaint_id, complaint)
    try:
        complaint = ComplaintService().change_status(complaint_id, "RESOLVED",
                                                     get_jwt_identity(), "Resolution submitted")
    except ValueError as exc:
        return response(False, str(exc), None, {"code": "INVALID_STATE", "details": []}, 409)
    AuditService().record(get_jwt_identity(), "COMPLAINT_RESOLVED", "COMPLAINT",
                          complaint_id, {"resolution_notes": notes})
    return response(True, "Resolution submitted", {"complaint": serialize(complaint)})


@staff_bp.post("/complaints/<complaint_id>/proof")
@require_roles("STAFF")
def proof(complaint_id):
    if not authorized_complaint(complaint_id):
        return response(False, "Complaint not found or unauthorized", None,
                        {"code": "FORBIDDEN", "details": []}, 403)
    file = request.files.get("file")
    try:
        safe_name = validate_upload(file, "proof")
    except ValueError as exc:
        messages = {
            "FILE_REQUIRED": "Proof file is required",
            "INVALID_FILE_NAME": "Invalid proof filename",
            "INVALID_FILE_EXTENSION": "Proof file extension is not allowed",
            "INVALID_FILE_TYPE": "Proof MIME type is not allowed",
            "EMPTY_FILE": "Proof file is empty",
            "FILE_TOO_LARGE": "Proof file exceeds the maximum allowed size",
        }
        code = str(exc)
        return response(False, messages.get(code, "Invalid proof file"), None,
                        {"code": code, "details": []}, 422)
    complaint["resolution_proof"] = safe_name
    ComplaintService().complaints.update(complaint_id, complaint)
    return response(True, "Resolution proof reference recorded",
                    {"filename": safe_name}, status=201)
