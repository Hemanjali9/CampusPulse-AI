from datetime import datetime, timezone

from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt

from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import new_id, utc_now
from app.utils.security import hash_password, verify_password


REVOKED_TOKENS = set()


class AuthService:
    def __init__(self):
        self.users = RepositoryFactory.users()

    def register_student(self, data):
        if self.users.get_by_email(data["email"]):
            raise ValueError("EMAIL_EXISTS")
        if self.users.get_by_student_id(data["student_id"]):
            raise ValueError("STUDENT_ID_EXISTS")
        now = utc_now()
        user = {
            "id": new_id("USR"),
            "full_name": data["full_name"],
            "email": data["email"].lower(),
            "student_id": data["student_id"],
            "department": data["department"],
            "year_of_study": data["year_of_study"],
            "phone": data.get("phone"),
            "password_hash": hash_password(data["password"]),
            "role": "STUDENT",
            "status": "ACTIVE",
            "created_at": now,
            "updated_at": now,
        }
        return self.users.create(user)

    def login(self, email, password):
        user = self.users.get_by_email(email)
        if not user or not verify_password(user["password_hash"], password):
            raise ValueError("INVALID_CREDENTIALS")
        if user["status"] != "ACTIVE":
            raise ValueError("ACCOUNT_INACTIVE")
        return user, *self.issue_tokens(user)

    def issue_tokens(self, user):
        claims = {"role": user["role"]}
        access = create_access_token(identity=user["id"], additional_claims=claims)
        refresh = create_refresh_token(identity=user["id"], additional_claims=claims)
        return access, refresh

    def create_tokens(self, user):
        claims = {"role": user["role"]}
        return (
            create_access_token(identity=user["id"], additional_claims=claims),
            create_refresh_token(identity=user["id"], additional_claims=claims),
        )

    def revoke_current_refresh(self):
        jti = get_jwt()["jti"]
        REVOKED_TOKENS.add(jti)

    def is_revoked(self, jti):
        return jti in REVOKED_TOKENS

    def change_password(self, user_id, current_password, new_password):
        user = self.users.get(user_id)
        if not user or not verify_password(user["password_hash"], current_password):
            raise ValueError("INVALID_CURRENT_PASSWORD")
        self.users.update(user_id, {
            "password_hash": hash_password(new_password),
            "updated_at": utc_now(),
        })
        return True

    def public_user(self, user):
        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "role": user["role"],
            "status": user["status"],
            "department": user.get("department"),
            "student_id": user.get("student_id"),
            "employee_id": user.get("employee_id"),
            "designation": user.get("designation"),
        }
