from flask import Blueprint
from flask_jwt_extended import get_jwt_identity

from app.middleware.error_handler import response
from app.middleware.role_middleware import require_roles
from app.storage.repository_factory import RepositoryFactory
from app.services.complaint_service import ComplaintService
from app.utils.helpers import serialize

department_bp = Blueprint("departments", __name__, url_prefix="/api/departments")


@department_bp.get("")
@require_roles("STUDENT", "STAFF", "ADMIN")
def list_departments():
    return response(True, "Departments",
                    {"departments": serialize(RepositoryFactory.departments().list())})


@department_bp.get("/<department_id>")
@require_roles("STAFF", "ADMIN")
def department_detail(department_id):
    department = RepositoryFactory.departments().get(department_id)
    if not department:
        return response(False, "Department not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    if __import__("flask").g.current_role == "STAFF":
        user = RepositoryFactory.users().get(get_jwt_identity())
        if user.get("department_id") != department_id:
            return response(False, "Forbidden", None,
                            {"code": "FORBIDDEN", "details": []}, 403)
    return response(True, "Department details", {"department": serialize(department)})


@department_bp.get("/<department_id>/complaints")
@require_roles("STAFF", "ADMIN")
def department_complaints(department_id):
    if __import__("flask").g.current_role == "STAFF":
        user = RepositoryFactory.users().get(get_jwt_identity())
        if user.get("department_id") != department_id:
            return response(False, "Forbidden", None,
                            {"code": "FORBIDDEN", "details": []}, 403)
    complaints = ComplaintService().list(assigned_department=department_id)
    return response(True, "Department complaints", {"complaints": serialize(complaints)})
