from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from flask import current_app


def hash_password(password):
    return generate_password_hash(password)


def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)


ALLOWED_UPLOAD_MIME_TYPES = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "pdf": "application/pdf",
}


def validate_upload(file, category="attachment"):
    if not file or not file.filename:
        raise ValueError("FILE_REQUIRED")

    filename = secure_filename(file.filename)
    if not filename or "." not in filename:
        raise ValueError("INVALID_FILE_NAME")

    extension = filename.rsplit(".", 1)[1].lower()
    configured = set(
        current_app.config.get(
            "UPLOAD_ALLOWED_EXTENSIONS",
            {"jpg", "jpeg", "png", "pdf"},
        )
    )
    if extension not in configured:
        raise ValueError("INVALID_FILE_EXTENSION")

    mime_type = (file.mimetype or "").lower()
    if ALLOWED_UPLOAD_MIME_TYPES.get(extension) != mime_type:
        raise ValueError("INVALID_FILE_TYPE")

    file.stream.seek(0, 2)
    size = file.stream.tell()
    file.stream.seek(0)
    max_size = int(current_app.config.get("MAX_CONTENT_LENGTH", 5 * 1024 * 1024))
    if size <= 0:
        raise ValueError("EMPTY_FILE")
    if size > max_size:
        raise ValueError("FILE_TOO_LARGE")

    return filename
