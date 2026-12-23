import pytest

from app import create_app
from app.storage.in_memory.user_store import USER_STORE
from app.storage.in_memory.complaint_store import COMPLAINT_STORE
from app.storage.in_memory.department_store import DEPARTMENT_STORE
from app.repositories.notification_repository import NOTIFICATION_STORE
from app.storage.in_memory.audit_store import AUDIT_STORE


@pytest.fixture(autouse=True)
def reset_stores():
    with USER_STORE.lock:
        USER_STORE.users.clear()
    with COMPLAINT_STORE.lock:
        COMPLAINT_STORE.complaints.clear()
    with DEPARTMENT_STORE.lock:
        DEPARTMENT_STORE.departments.clear()
    with NOTIFICATION_STORE.lock:
        NOTIFICATION_STORE.notifications.clear()
    with AUDIT_STORE.lock:
        AUDIT_STORE.events.clear()
    yield


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret-long-enough-for-hmac-signing-32",
        "JWT_SECRET_KEY": "test-jwt-secret-long-enough-for-hmac-signing-32",
        "ENV": "development",
        "FRONTEND_URL": "http://localhost:5173",
        "MAX_CONTENT_LENGTH": 5242880,
        "AI_MODE": "mock",
        "GOOGLE_CLIENT_ID": "campuspulse-test-client",
        "GOOGLE_ALLOWED_EMAIL_DOMAINS": {"college.edu"},
    })
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def register_student(client, suffix="1"):
    response = client.post("/api/auth/register", json={
        "full_name": f"Student {suffix}",
        "email": f"student{suffix}@college.edu",
        "student_id": f"STU{suffix}",
        "department": "Computer Science",
        "year_of_study": 2,
        "phone": "1234567890",
        "password": "StrongPass123",
        "confirm_password": "StrongPass123",
    })
    return response


def login(client, email, password="StrongPass123"):
    return client.post("/api/auth/login", json={"email": email, "password": password})
