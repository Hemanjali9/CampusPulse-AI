from backend.tests.conftest import register_student, login
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import utc_now
from app.utils.security import hash_password


def test_register_duplicate_email_and_login(client):
    first = register_student(client)
    assert first.status_code == 201
    duplicate = register_student(client)
    assert duplicate.status_code == 409
    logged = login(client, "student1@college.edu")
    assert logged.status_code == 200
    data = logged.get_json()["data"]
    assert data["access_token"]
    assert data["refresh_token"]


def test_protected_route_requires_token(client):
    response = client.get("/api/students/profile")
    assert response.status_code == 401


def test_password_hashing_and_change_password(client):
    register_student(client)
    logged = login(client, "student1@college.edu")
    token = logged.get_json()["data"]["access_token"]
    response = client.post("/api/auth/change-password",
                           headers={"Authorization": f"Bearer {token}"},
                           json={"current_password": "StrongPass123",
                                 "new_password": "NewStrongPass123"})
    assert response.status_code == 200


def test_staff_and_admin_password_login(client):
    users = RepositoryFactory.users()
    for role, email in (
        ("STAFF", "staff@college.edu"),
        ("ADMIN", "admin@college.edu"),
    ):
        users.create({
            "id": f"{role}-1",
            "full_name": role.title(),
            "email": email,
            "password_hash": hash_password("StrongPass123"),
            "role": role,
            "status": "ACTIVE",
            "created_at": utc_now(),
            "updated_at": utc_now(),
        })
        result = login(client, email)
        assert result.status_code == 200
        assert result.get_json()["data"]["user"]["role"] == role
