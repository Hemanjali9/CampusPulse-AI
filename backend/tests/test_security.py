from backend.tests.conftest import register_student, login
from flask_jwt_extended import create_access_token
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import utc_now
from app.utils.security import hash_password


def test_student_cannot_access_admin(client):
    register_student(client)
    token = login(client, "student1@college.edu").get_json()["data"]["access_token"]
    response = client.get("/api/admin/dashboard",
                          headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_staff_cannot_access_admin(client):
    users = RepositoryFactory.users()
    user = {
        "id": "staff-user",
        "full_name": "Staff User",
        "email": "staff@college.edu",
        "password_hash": hash_password("StrongPass123"),
        "role": "STAFF",
        "status": "ACTIVE",
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }
    users.create(user)
    token = login(client, user["email"]).get_json()["data"]["access_token"]
    response = client.get(
        "/api/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_invalid_and_expired_style_tokens(client):
    response = client.get("/api/auth/me",
                          headers={"Authorization": "Bearer invalid.token"})
    assert response.status_code in {401, 422}


def test_backend_user_record_overrides_tampered_role_claim(client, app):
    register_student(client)
    user = RepositoryFactory.users().get_by_email("student1@college.edu")
    with app.app_context():
        token = create_access_token(
            identity=user["id"],
            additional_claims={"role": "ADMIN"},
        )
    response = client.get(
        "/api/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_inactive_account_cannot_use_existing_access_token(client, app):
    users = RepositoryFactory.users()
    user = {
        "id": "inactive-admin",
        "full_name": "Inactive",
        "email": "inactive-admin@college.edu",
        "password_hash": hash_password("StrongPass123"),
        "role": "ADMIN",
        "status": "ACTIVE",
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }
    users.create(user)
    with app.app_context():
        token = create_access_token(
            identity=user["id"],
            additional_claims={"role": "ADMIN"},
        )
    users.update(user["id"], {"status": "INACTIVE"})
    response = client.get(
        "/api/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401
