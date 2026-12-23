from backend.tests.conftest import register_student, login
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import new_id, utc_now
from app.utils.security import hash_password


def student_token(client):
    register_student(client)
    return login(client, "student1@college.edu").get_json()["data"]["access_token"]


def test_create_and_retrieve_complaint(client):
    token = student_token(client)
    response = client.post("/api/complaints",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "Internet unavailable",
              "description": "The campus wifi network is unavailable in classroom 101",
              "category": "WIFI_NETWORK",
              "campus_building": "Main Block"})
    assert response.status_code == 201
    complaint = response.get_json()["data"]["complaint"]
    assert complaint["status"] == "SUBMITTED"
    assert complaint["ai_analysis"]["priority"]["priority"] in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}

    detail = client.get(f"/api/complaints/{complaint['id']}",
                        headers={"Authorization": f"Bearer {token}"})
    assert detail.status_code == 200


def test_unauthorized_student_cannot_read_other_complaint(client):
    first_token = student_token(client)
    created = client.post("/api/complaints", headers={"Authorization": f"Bearer {first_token}"}, json={
        "title": "Water leak",
        "description": "There is a water pipe leak near the corridor",
        "category": "WATER_SUPPLY",
    }).get_json()["data"]["complaint"]

    register_student(client, "2")
    second_login = login(client, "student2@college.edu")
    second_token = second_login.get_json()["data"]["access_token"]
    detail = client.get(f"/api/complaints/{created['id']}",
                        headers={"Authorization": f"Bearer {second_token}"})
    assert detail.status_code == 403


def test_invalid_status_transition(client):
    token = student_token(client)
    created = client.post("/api/complaints", headers={"Authorization": f"Bearer {token}"}, json={
        "title": "Broken chair",
        "description": "A chair is broken in a classroom",
        "category": "CLASSROOM",
    }).get_json()["data"]["complaint"]
    from app.storage.repository_factory import RepositoryFactory
    users = RepositoryFactory.users()
    admin = {
        "id": "admin-test", "full_name": "Admin", "email": "admin@college.edu",
        "password_hash": hash_password("AdminPass123"), "role": "ADMIN",
        "status": "ACTIVE", "created_at": utc_now(), "updated_at": utc_now(),
    }
    users.create(admin)
    login_response = client.post("/api/auth/login", json={
        "email": "admin@college.edu", "password": "AdminPass123"})
    admin_token = login_response.get_json()["data"]["access_token"]
    invalid = client.post(f"/api/admin/complaints/{created['id']}/assign",
                          headers={"Authorization": f"Bearer {admin_token}"}, json={})
    assert invalid.status_code == 422
