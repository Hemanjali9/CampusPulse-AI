import time

import pytest

from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import utc_now
from app.utils.security import hash_password


def create_account(role, email, status="ACTIVE"):
    user = {
        "id": f"{role}-google-test",
        "full_name": "Google Test User",
        "email": email,
        "password_hash": hash_password("StrongPass123"),
        "role": role,
        "status": status,
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }
    RepositoryFactory.users().create(user)
    return user


def google_claims(email, **overrides):
    return {
        "iss": "https://accounts.google.com",
        "aud": "campuspulse-test-client",
        "exp": time.time() + 300,
        "email_verified": True,
        "email": email,
        "sub": "google-subject-123",
        **overrides,
    }


def stub_google_verification(monkeypatch, claims):
    monkeypatch.setattr(
        "app.services.google_auth_service.id_token.verify_oauth2_token",
        lambda credential, request, audience: claims,
    )


@pytest.mark.parametrize(
    ("role", "email"),
    [
        ("STUDENT", "student-google@college.edu"),
        ("STAFF", "staff-google@college.edu"),
        ("ADMIN", "admin-google@college.edu"),
    ],
)
def test_google_login_issues_existing_user_role_tokens(client, monkeypatch, role, email):
    create_account(role, email)
    stub_google_verification(monkeypatch, google_claims(email))
    response = client.post("/api/auth/google", json={"credential": "controlled-test-credential"})

    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["user"]["role"] == role
    assert data["access_token"]
    assert data["refresh_token"]
    assert RepositoryFactory.users().get_by_email(email)["google_sub"] == "google-subject-123"


@pytest.mark.parametrize(
    ("claims", "expected_status", "expected_code"),
    [
        ({"iss": "https://malicious.example", "aud": "campuspulse-test-client",
          "exp": time.time() + 100, "email_verified": True,
          "email": "student-google@college.edu", "sub": "sub"}, 401, "INVALID_GOOGLE_ISSUER"),
        (None, 401, "INVALID_GOOGLE_TOKEN"),
        ({"iss": "https://accounts.google.com", "aud": "campuspulse-test-client",
          "exp": time.time() - 1, "email_verified": True,
          "email": "student-google@college.edu", "sub": "sub"}, 401, "EXPIRED_GOOGLE_TOKEN"),
        ({"iss": "https://accounts.google.com", "aud": "campuspulse-test-client",
          "exp": time.time() + 100, "email_verified": False,
          "email": "student-google@college.edu", "sub": "sub"}, 403, "UNVERIFIED_GOOGLE_EMAIL"),
        ({"iss": "https://accounts.google.com", "aud": "wrong-client",
          "exp": time.time() + 100, "email_verified": True,
          "email": "student-google@college.edu", "sub": "sub"}, 401, "INVALID_GOOGLE_AUDIENCE"),
    ],
)
def test_google_login_rejects_invalid_claims(
    client, monkeypatch, claims, expected_status, expected_code
):
    create_account("STUDENT", "student-google@college.edu")
    if claims is None:
        monkeypatch.setattr(
            "app.services.google_auth_service.id_token.verify_oauth2_token",
            lambda *args, **kwargs: (_ for _ in ()).throw(ValueError("invalid signature")),
        )
    else:
        stub_google_verification(monkeypatch, claims)

    response = client.post("/api/auth/google", json={"credential": "controlled-test-credential"})
    assert response.status_code == expected_status
    assert response.get_json()["error"]["code"] == expected_code


def test_google_login_requires_existing_active_account_and_allowed_domain(client, monkeypatch):
    stub_google_verification(
        monkeypatch,
        google_claims("unknown@college.edu"),
    )
    missing = client.post("/api/auth/google", json={"credential": "credential"})
    assert missing.status_code == 404
    assert missing.get_json()["error"]["code"] == "ACCOUNT_NOT_FOUND"

    create_account("STAFF", "inactive@college.edu", status="INACTIVE")
    stub_google_verification(monkeypatch, google_claims("inactive@college.edu"))
    inactive = client.post("/api/auth/google", json={"credential": "credential"})
    assert inactive.status_code == 403
    assert inactive.get_json()["error"]["code"] == "ACCOUNT_INACTIVE"

def test_google_email_domain_and_linked_subject_restrictions(client, monkeypatch):
    create_account("STUDENT", "student-google@college.edu")
    stub_google_verification(monkeypatch, google_claims("student-google@other.edu"))
    domain_denied = client.post(
        "/api/auth/google",
        json={"credential": "credential"},
    )
    assert domain_denied.status_code == 403
    assert domain_denied.get_json()["error"]["code"] == "GOOGLE_EMAIL_DOMAIN_NOT_ALLOWED"

    account = RepositoryFactory.users().get_by_email("student-google@college.edu")
    RepositoryFactory.users().update(account["id"], {"google_sub": "other-google-subject"})
    stub_google_verification(monkeypatch, google_claims("student-google@college.edu"))
    mismatch = client.post("/api/auth/google", json={"credential": "credential"})
    assert mismatch.status_code == 403
    assert mismatch.get_json()["error"]["code"] == "GOOGLE_ACCOUNT_MISMATCH"


def test_google_auth_unconfigured_returns_service_unavailable(client):
    with client.application.app_context():
        client.application.config["GOOGLE_CLIENT_ID"] = ""
    response = client.post("/api/auth/google", json={"credential": "credential"})
    assert response.status_code == 503
    assert response.get_json()["error"]["code"] == "SERVICE_UNAVAILABLE"
