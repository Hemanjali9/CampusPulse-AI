from flask import Blueprint, jsonify, Response

health_bp = Blueprint("system", __name__)


@health_bp.get("/health")
def health():
    return jsonify({
        "success": True,
        "message": "Backend is healthy",
        "data": {"status": "ok", "database": "in-memory"},
        "error": None,
    })


@health_bp.get("/api/docs")
def docs():
    html = """<!doctype html>
<html><head><meta charset="utf-8"><title>CampusPulse API</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css">
</head><body><div id="swagger-ui"></div>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url:'/api/openapi.json',dom_id:'#swagger-ui'});</script>
</body></html>"""
    return Response(html, mimetype="text/html")


@health_bp.get("/api/openapi.json")
def openapi():
    spec = {
        "openapi": "3.0.3",
        "info": {"title": "CampusPulse AI Backend", "version": "1.0.0"},
        "servers": [{"url": "/"}],
        "paths": {
            "/api/auth/register": {"post": {"summary": "Register a student"}},
            "/api/auth/login": {"post": {"summary": "Login"}},
            "/api/complaints": {
                "post": {"summary": "Create complaint"},
                "get": {"summary": "List authorized complaints"},
            },
        },
    }
    return jsonify(spec)
