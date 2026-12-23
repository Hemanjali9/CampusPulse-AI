from functools import wraps

from flask_jwt_extended import get_jwt, verify_jwt_in_request
from flask import g

from app.middleware.error_handler import response
from app.storage.repository_factory import RepositoryFactory


def require_roles(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            identity = claims.get("sub")
            user = RepositoryFactory.users().get(identity)
            if not user or user.get("status") != "ACTIVE":
                return response(False, "Authentication required", None,
                                {"code": "UNAUTHORIZED", "details": []}, 401)
            role = user.get("role")
            g.current_role = role
            g.current_identity = identity
            g.current_user = user
            if role not in allowed_roles:
                return response(False, "Insufficient permissions", None,
                                {"code": "FORBIDDEN", "details": []}, 403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator
