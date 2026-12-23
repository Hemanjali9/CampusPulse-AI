import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from app.config import Config


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if isinstance(config_object, dict):
        app.config.update(config_object)
    elif config_object is not None:
        app.config.from_object(config_object)

    Config.validate(app.config)
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["FRONTEND_URL"]}},
        supports_credentials=True,
    )
    app.extensions["jwt"] = JWTManager(app)

    @app.extensions["jwt"].expired_token_loader
    def expired_token(_header, _payload):
        from app.middleware.error_handler import response
        return response(False, "Token has expired", None,
                        {"code": "TOKEN_EXPIRED", "details": []}, 401)

    @app.extensions["jwt"].invalid_token_loader
    def invalid_token(_reason):
        from app.middleware.error_handler import response
        return response(False, "Invalid token", None,
                        {"code": "INVALID_TOKEN", "details": []}, 422)

    @app.extensions["jwt"].unauthorized_loader
    def missing_token(_reason):
        from app.middleware.error_handler import response
        return response(False, "Authentication required", None,
                        {"code": "UNAUTHORIZED", "details": []}, 401)

    from app.middleware.error_handler import register_error_handlers
    from app.routes.auth_routes import auth_bp
    from app.routes.student_routes import student_bp
    from app.routes.complaint_routes import complaint_bp
    from app.routes.staff_routes import staff_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.department_routes import department_bp
    from app.routes.notification_routes import notification_bp
    from app.routes.analytics_routes import analytics_bp
    from app.routes.health_routes import health_bp

    register_error_handlers(app)
    for blueprint in (
        auth_bp,
        student_bp,
        complaint_bp,
        staff_bp,
        admin_bp,
        department_bp,
        notification_bp,
        analytics_bp,
        health_bp,
    ):
        app.register_blueprint(blueprint)

    _bootstrap_admin(app)

    return app


def _bootstrap_admin(app):
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")
    if not email or not password:
        return
    from app.storage.repository_factory import RepositoryFactory
    from app.utils.helpers import new_id, utc_now
    from app.utils.security import hash_password
    users = RepositoryFactory.users()
    if users.get_by_email(email):
        return
    users.create({
        "id": new_id("USR"),
        "full_name": "System Administrator",
        "email": email.lower(),
        "password_hash": hash_password(password),
        "role": "ADMIN",
        "status": "ACTIVE",
        "created_at": utc_now(),
        "updated_at": utc_now(),
    })
