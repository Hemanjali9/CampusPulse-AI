from flask import jsonify
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException
from flask import request


def response(success, message, data=None, error=None, status=200):
    return jsonify({
        "success": success,
        "message": message,
        "data": data,
        "error": error,
    }), status


def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(exc):
        return response(False, "Invalid request", None,
                        {"code": "BAD_REQUEST", "details": []}, 400)

    @app.errorhandler(ValidationError)
    def pydantic_error(exc):
        details = [
            {"field": ".".join(str(x) for x in err["loc"]), "message": err["msg"]}
            for err in exc.errors()
        ]
        return response(False, "Invalid request", None,
                       {"code": "VALIDATION_ERROR", "details": details}, 422)

    @app.errorhandler(HTTPException)
    def http_error(exc):
        code = exc.code or 500
        name = exc.name.upper().replace(" ", "_")
        return response(False, exc.description, None,
                       {"code": name, "details": []}, code)

    @app.errorhandler(Exception)
    def unexpected_error(exc):
        app.logger.exception("Unhandled application error")
        return response(False, "Internal server error", None,
                       {"code": "INTERNAL_ERROR", "details": []}, 500)
