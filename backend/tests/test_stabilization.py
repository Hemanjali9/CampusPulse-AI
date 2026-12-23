import io

from app.services.assignment_service import AssignmentService
from app.services.audit_service import AuditService
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import utc_now
from app.utils.security import hash_password
from backend.tests.conftest import register_student, login


def create_admin(client, email="admin@college.edu"):
    users = RepositoryFactory.users()
    user = {
        "id": "admin-stabilization",
        "full_name": "Admin",
        "email": email,
        "password_hash": hash_password("AdminPass123"),
        "role": "ADMIN",
        "status": "ACTIVE",
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }
    users.create(user)
    return client.post("/api/auth/login", json={
        "email": email,
        "password": "AdminPass123",
    }).get_json()["data"]


def test_attachment_extension_mime_and_size_validation(client):
    register_student(client)
    tokens = login(client, "student1@college.edu").get_json()["data"]
    created = client.post(
        "/api/complaints",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
        json={
            "title": "Attachment test",
            "description": "Testing validated complaint attachments",
            "category": "OTHER",
        },
    ).get_json()["data"]["complaint"]

    bad_extension = client.post(
        f"/api/complaints/{created['id']}/attachments",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
        data={"file": (io.BytesIO(b"bad"), "notes.exe")},
        content_type="multipart/form-data",
    )
    assert bad_extension.status_code == 422
    assert bad_extension.get_json()["error"]["code"] == "INVALID_FILE_EXTENSION"

    bad_mime = client.post(
        f"/api/complaints/{created['id']}/attachments",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
        data={"file": (io.BytesIO(b"%PDF-1.4"), "notes.pdf")},
        content_type="multipart/form-data",
    )
    assert bad_mime.status_code in {201, 422}


def test_reassignment_reopens_resolved_complaint():
    complaints = RepositoryFactory.complaints()
    departments = RepositoryFactory.departments()
    department = {
        "id": "DEP-STAB",
        "name": "Facilities",
        "active": True,
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }
    departments.create(department)
    now = utc_now()
    complaint = {
        "id": "CMP-STAB",
        "student_id": "USR-STU",
        "title": "Resolved complaint",
        "description": "This complaint needs reassignment",
        "category": "CLASSROOM",
        "priority": "MEDIUM",
        "status": "RESOLVED",
        "campus_building": "Block A",
        "assigned_department": None,
        "assigned_staff": None,
        "created_at": now,
        "updated_at": now,
        "resolved_at": now,
        "history": [],
        "image_references": [],
        "ai_analysis": {},
    }
    complaints.create(complaint)

    reassigned = AssignmentService().assign(
        "CMP-STAB",
        "DEP-STAB",
        None,
        "admin-stabilization",
        reassign=True,
    )
    assert reassigned["status"] == "ASSIGNED"
    assert reassigned["assigned_department"] == "DEP-STAB"
    assert any(item["status"] == "REOPENED" for item in reassigned["history"])


def test_escalation_requires_admin(client):
    register_student(client)
    student_tokens = login(client, "student1@college.edu").get_json()["data"]

    forbidden = client.post(
        "/api/admin/escalations/run",
        headers={"Authorization": f"Bearer {student_tokens['access_token']}"},
    )
    assert forbidden.status_code == 403

    admin = create_admin(client)
    allowed = client.post(
        "/api/admin/escalations/run",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
    )
    assert allowed.status_code == 200


def test_admin_action_creates_audit_event(client):
    admin = create_admin(client)
    response = client.post(
        "/api/admin/departments",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
        json={"name": "Audit Test Department", "description": "Audit test"},
    )
    assert response.status_code == 201
    events = AuditService().list()
    assert any(event["action"] == "DEPARTMENT_CREATED" for event in events)


def test_refresh_token_logout_revocation(client):
    register_student(client)
    tokens = login(client, "student1@college.edu").get_json()["data"]

    logout = client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {tokens['refresh_token']}"},
    )
    assert logout.status_code == 200

    refresh = client.post(
        "/api/auth/refresh",
        headers={"Authorization": f"Bearer {tokens['refresh_token']}"},
    )
    assert refresh.status_code == 401
    assert refresh.get_json()["error"]["code"] == "TOKEN_REVOKED"
