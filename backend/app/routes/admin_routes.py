from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity

from app.middleware.error_handler import response
from app.middleware.role_middleware import require_roles
from app.services.analytics_service import AnalyticsService
from app.services.assignment_service import AssignmentService
from app.services.escalation_service import EscalationService
from app.services.auth_service import AuthService
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import new_id, utc_now, serialize
from app.utils.security import hash_password
from app.services.audit_service import AuditService
from app.services.escalation_service import EscalationService

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/dashboard")
@require_roles("ADMIN")
def dashboard():
    return response(True, "Admin dashboard", AnalyticsService().dashboard())


@admin_bp.get("/complaints")
@require_roles("ADMIN")
def complaints():
    from app.services.complaint_service import ComplaintService
    filters = {}
    if request.args.get("status"):
        filters["status"] = request.args["status"].upper()
    if request.args.get("category"):
        filters["category"] = request.args["category"].upper()
    complaints = ComplaintService().list(**filters)
    return response(True, "All complaints", {"complaints": serialize(complaints)})


@admin_bp.post("/staff")
@require_roles("ADMIN")
def create_staff():
    body = request.get_json(silent=True) or {}
    required = ("full_name", "email", "employee_id", "department_id", "designation", "password")
    missing = [field for field in required if not body.get(field)]
    if missing:
        return response(False, "Missing required staff fields", None,
                        {"code": "VALIDATION_ERROR", "details": missing}, 422)
    users = RepositoryFactory.users()
    if users.get_by_email(body["email"]) or next(
        (u for u in users.list() if u.get("employee_id") == body["employee_id"]), None
    ):
        return response(False, "Staff email or employee ID already exists", None,
                        {"code": "CONFLICT", "details": []}, 409)
    user = {
        "id": new_id("USR"), "full_name": body["full_name"], "email": body["email"].lower(),
        "employee_id": body["employee_id"], "department_id": body["department_id"],
        "designation": body["designation"], "password_hash": hash_password(body["password"]),
        "role": "STAFF", "status": body.get("status", "ACTIVE"),
        "created_at": utc_now(), "updated_at": utc_now(),
    }
    users.create(user)
    AuditService().record(get_jwt_identity(), "STAFF_CREATED", "USER", user["id"],
                          {"email": user["email"], "department_id": user["department_id"]})
    return response(True, "Staff account created",
                    {"user": serialize(AuthService().public_user(user))}, status=201)


@admin_bp.get("/users")
@require_roles("ADMIN")
def users():
    users = RepositoryFactory.users().list(role=request.args.get("role")) if request.args.get("role") else RepositoryFactory.users().list()
    return response(True, "Users",
                    {"users": serialize([AuthService().public_user(u) for u in users])})


@admin_bp.patch("/users/<user_id>/status")
@require_roles("ADMIN")
def user_status(user_id):
    body = request.get_json(silent=True) or {}
    status = body.get("status")
    if status not in {"ACTIVE", "INACTIVE", "PENDING_VERIFICATION"}:
        return response(False, "Invalid account status", None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    user = RepositoryFactory.users().update(user_id, {"status": status, "updated_at": utc_now()})
    if not user:
        return response(False, "User not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    AuditService().record(get_jwt_identity(), "USER_STATUS_CHANGED", "USER", user_id,
                          {"status": status})
    return response(True, "Account status updated",
                    {"user": serialize(AuthService().public_user(user))})


@admin_bp.get("/departments")
@require_roles("ADMIN")
def departments():
    items = RepositoryFactory.departments().list()
    return response(True, "Departments", {"departments": serialize(items)})


@admin_bp.post("/departments")
@require_roles("ADMIN")
def create_department():
    body = request.get_json(silent=True) or {}
    name = body.get("name")
    if not name:
        return response(False, "Department name is required", None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    item = {
        "id": new_id("DEP"), "name": name, "description": body.get("description"),
        "active": body.get("active", True), "created_at": utc_now(), "updated_at": utc_now(),
    }
    RepositoryFactory.departments().create(item)
    AuditService().record(get_jwt_identity(), "DEPARTMENT_CREATED", "DEPARTMENT", item["id"],
                          {"name": name})
    return response(True, "Department created", {"department": serialize(item)}, status=201)


@admin_bp.patch("/departments/<department_id>")
@require_roles("ADMIN")
def update_department(department_id):
    body = request.get_json(silent=True) or {}
    body["updated_at"] = utc_now()
    item = RepositoryFactory.departments().update(department_id, body)
    if not item:
        return response(False, "Department not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    AuditService().record(get_jwt_identity(), "DEPARTMENT_UPDATED", "DEPARTMENT", department_id,
                          body)
    return response(True, "Department updated", {"department": serialize(item)})


@admin_bp.post("/complaints/<complaint_id>/assign")
@require_roles("ADMIN")
def assign(complaint_id):
    body = request.get_json(silent=True) or {}
    department_id = body.get("department_id")
    if not department_id:
        return response(False, "department_id is required", None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    if not RepositoryFactory.departments().get(department_id):
        return response(False, "Department not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    try:
        complaint = AssignmentService().assign(complaint_id, department_id,
                                               body.get("staff_id"), get_jwt_identity())
    except ValueError as exc:
        return response(False, str(exc), None, {"code": "VALIDATION_ERROR", "details": []}, 422)
    if not complaint:
        return response(False, "Complaint not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    AuditService().record(get_jwt_identity(), "COMPLAINT_ASSIGNED", "COMPLAINT", complaint_id,
                          {"department_id": department_id, "staff_id": body.get("staff_id")})
    return response(True, "Complaint assigned", {"complaint": serialize(complaint)})


@admin_bp.post("/complaints/<complaint_id>/reassign")
@require_roles("ADMIN")
def reassign(complaint_id):
    body = request.get_json(silent=True) or {}
    department_id = body.get("department_id")
    if not department_id:
        return response(False, "department_id is required", None,
                        {"code": "VALIDATION_ERROR", "details": []}, 422)
    try:
        complaint = AssignmentService().assign(complaint_id, department_id,
                                               body.get("staff_id"), get_jwt_identity(), reassign=True)
    except ValueError as exc:
        return response(False, str(exc), None, {"code": "VALIDATION_ERROR", "details": []}, 422)
    if not complaint:
        return response(False, "Complaint not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    AuditService().record(get_jwt_identity(), "COMPLAINT_REASSIGNED", "COMPLAINT", complaint_id,
                          {"department_id": department_id, "staff_id": body.get("staff_id")})
    return response(True, "Complaint reassigned", {"complaint": serialize(complaint)})


@admin_bp.post("/escalations/run")
@require_roles("ADMIN")
def run_escalations():
    escalations = EscalationService().run()
    for escalation in escalations:
        AuditService().record(
            get_jwt_identity(),
            "ESCALATION_CREATED",
            "COMPLAINT",
            escalation["complaint_id"],
            {"priority": escalation["priority"], "reason": escalation["reason"]},
        )
    return response(True, "Escalation check completed",
                    {"created": len(escalations), "escalations": serialize(escalations)})


@admin_bp.get("/escalations")
@require_roles("ADMIN")
def escalations():
    items = []
    for complaint in RepositoryFactory.complaints().list():
        items.extend(complaint.get("escalations", []))
    return response(True, "Escalations", {"escalations": serialize(items)})


@admin_bp.post("/escalations/<complaint_id>/resolve")
@require_roles("ADMIN")
def resolve_escalation(complaint_id):
    complaint = RepositoryFactory.complaints().get(complaint_id)
    if not complaint:
        return response(False, "Complaint not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    if complaint.get("escalations"):
        for escalation in complaint["escalations"]:
            escalation["resolved"] = True
        RepositoryFactory.complaints().update(complaint_id, {"escalations": complaint["escalations"]})
    AuditService().record(get_jwt_identity(), "ESCALATION_RESOLVED", "COMPLAINT", complaint_id)
    return response(True, "Escalation resolved", {"complaint": serialize(complaint)})


@admin_bp.get("/analytics")
@require_roles("ADMIN")
def analytics():
    return response(True, "Analytics", AnalyticsService().analytics())


@admin_bp.get("/heatmap")
@require_roles("ADMIN")
def heatmap():
    return response(True, "Campus heatmap", {"locations": AnalyticsService().heatmap()})
