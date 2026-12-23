from datetime import datetime, timezone

from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2 import id_token

from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import utc_now


class GoogleAuthService:
    def __init__(self, client_id, allowed_email_domains=None):
        self.client_id = client_id
        self.allowed_email_domains = allowed_email_domains or set()
        self.users = RepositoryFactory.users()

    def verify_credential(self, credential):
        if not self.client_id:
            raise RuntimeError("GOOGLE_AUTH_NOT_CONFIGURED")
        try:
            claims = id_token.verify_oauth2_token(
                credential,
                Request(),
                audience=self.client_id,
            )
        except (ValueError, GoogleAuthError) as exc:
            raise ValueError("INVALID_GOOGLE_TOKEN") from exc

        if claims.get("iss") not in {"accounts.google.com", "https://accounts.google.com"}:
            raise ValueError("INVALID_GOOGLE_ISSUER")
        if claims.get("aud") != self.client_id:
            raise ValueError("INVALID_GOOGLE_AUDIENCE")
        expires_at = claims.get("exp")
        if not expires_at or float(expires_at) <= datetime.now(timezone.utc).timestamp():
            raise ValueError("EXPIRED_GOOGLE_TOKEN")
        if claims.get("email_verified") is not True:
            raise ValueError("UNVERIFIED_GOOGLE_EMAIL")
        if not claims.get("sub") or not claims.get("email"):
            raise ValueError("INVALID_GOOGLE_TOKEN")
        return claims

    def authenticate(self, credential):
        claims = self.verify_credential(credential)
        email = claims["email"].strip().lower()
        domain = email.rpartition("@")[2]
        if self.allowed_email_domains and domain not in self.allowed_email_domains:
            raise ValueError("GOOGLE_EMAIL_DOMAIN_NOT_ALLOWED")

        user = self.users.get_by_email(email)
        if not user:
            raise ValueError("ACCOUNT_NOT_FOUND")
        if user.get("status") != "ACTIVE":
            raise ValueError("ACCOUNT_INACTIVE")

        existing_sub = user.get("google_sub")
        if existing_sub and existing_sub != claims["sub"]:
            raise ValueError("GOOGLE_ACCOUNT_MISMATCH")
        if not existing_sub:
            self.users.update(user["id"], {
                "google_sub": claims["sub"],
                "updated_at": utc_now(),
            })

        return user
