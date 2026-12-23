from flask import Blueprint, request
from flask_jwt_extended import (
    jwt_required, get_jwt_identity, get_jwt,
)

from app.middleware.error_handler import response
from app.services.auth_service import AuthService
from app.schemas.auth_schema import (
    RegisterSchema,
    LoginSchema,
    GoogleLoginSchema,
    ChangePasswordSchema,
)
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import serialize
from app.services.audit_service import AuditService
from app.services.google_auth_service import GoogleAuthService
from flask import current_app

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = RegisterSchema.model_validate(request.get_json(silent=True) or {})
    try:
        user = AuthService().register_student(data.model_dump())
    except ValueError as exc:
        if str(exc) == "EMAIL_EXISTS":
            return response(False, "Email already exists", None,
                            {"code": "CONFLICT", "details": []}, 409)
        if str(exc) == "STUDENT_ID_EXISTS":
            return response(False, "Student ID already exists", None,
                            {"code": "CONFLICT", "details": []}, 409)
        raise
    return response(True, "Student registered successfully",
                    {"user": serialize(AuthService().public_user(user))}, status=201)


@auth_bp.post("/login")
def login():
    data = LoginSchema.model_validate(request.get_json(silent=True) or {})
    try:
        user, access, refresh = AuthService().login(data.email, data.password)
    except ValueError as exc:
        if str(exc) == "ACCOUNT_INACTIVE":
            return response(False, "Account is inactive", None,
                            {"code": "FORBIDDEN", "details": []}, 403)
        return response(False, "Invalid email or password", None,
                        {"code": "INVALID_CREDENTIALS", "details": []}, 401)
    return response(True, "Login successful", {
        "access_token": access,
        "refresh_token": refresh,
        "user": serialize(AuthService().public_user(user)),
    })


@auth_bp.post("/google")
def google_login():
    data = GoogleLoginSchema.model_validate(request.get_json(silent=True) or {})
    service = GoogleAuthService(
        current_app.config.get("GOOGLE_CLIENT_ID", ""),
        current_app.config.get("GOOGLE_ALLOWED_EMAIL_DOMAINS", set()),
    )
    try:
        user = service.authenticate(data.credential)
    except RuntimeError as exc:
        if str(exc) == "GOOGLE_AUTH_NOT_CONFIGURED":
            return response(False, "Google sign-in is not configured", None,
                            {"code": "SERVICE_UNAVAILABLE", "details": []}, 503)
        raise
    except ValueError as exc:
        code = str(exc)
        messages = {
            "INVALID_GOOGLE_TOKEN": ("Invalid Google credential", 401),
            "INVALID_GOOGLE_ISSUER": ("Invalid Google credential issuer", 401),
            "INVALID_GOOGLE_AUDIENCE": ("Google credential audience is invalid", 401),
            "EXPIRED_GOOGLE_TOKEN": ("Google credential has expired", 401),
            "UNVERIFIED_GOOGLE_EMAIL": ("Google email must be verified", 403),
            "GOOGLE_EMAIL_DOMAIN_NOT_ALLOWED": ("Google email domain is not allowed", 403),
            "ACCOUNT_NOT_FOUND": ("No CampusPulse account matches this Google email", 404),
            "ACCOUNT_INACTIVE": ("Account is inactive", 403),
            "GOOGLE_ACCOUNT_MISMATCH": ("Google account does not match the linked account", 403),
        }
        message, status = messages.get(code, ("Google authentication failed", 401))
        return response(False, message, None, {"code": code, "details": []}, status)

    access, refresh_token = AuthService().issue_tokens(user)
    return response(True, "Google sign-in successful", {
        "access_token": access,
        "refresh_token": refresh_token,
        "user": serialize(AuthService().public_user(user)),
    })


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    service = AuthService()
    claims = get_jwt()
    if service.is_revoked(claims["jti"]):
        return response(False, "Refresh token revoked", None,
                        {"code": "TOKEN_REVOKED", "details": []}, 401)
    user = RepositoryFactory.users().get(get_jwt_identity())
    if not user or user["status"] != "ACTIVE":
        return response(False, "Unauthorized", None,
                        {"code": "UNAUTHORIZED", "details": []}, 401)
    access, _ = service.create_tokens(user)
    return response(True, "Access token refreshed", {"access_token": access})


@auth_bp.post("/logout")
@jwt_required(refresh=True)
def logout():
    AuthService().revoke_current_refresh()
    AuditService().record(get_jwt_identity(), "USER_LOGOUT", "USER", get_jwt_identity())
    return response(True, "Logout successful", {})


@auth_bp.get("/me")
@jwt_required()
def me():
    user = RepositoryFactory.users().get(get_jwt_identity())
    if not user:
        return response(False, "User not found", None,
                        {"code": "NOT_FOUND", "details": []}, 404)
    return response(True, "Authenticated user", {
        "user": serialize(AuthService().public_user(user))
    })


@auth_bp.post("/change-password")
@jwt_required()
def change_password():
    data = ChangePasswordSchema.model_validate(request.get_json(silent=True) or {})
    try:
        AuthService().change_password(get_jwt_identity(), data.current_password, data.new_password)
    except ValueError:
        return response(False, "Current password is incorrect", None,
                        {"code": "INVALID_PASSWORD", "details": []}, 400)
    return response(True, "Password changed successfully", {})
