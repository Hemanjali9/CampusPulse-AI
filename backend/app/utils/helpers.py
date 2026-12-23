from datetime import datetime, timezone
from uuid import uuid4


def utc_now():
    return datetime.now(timezone.utc)


def new_id(prefix):
    return f"{prefix}-{uuid4().hex[:12]}"


def iso(dt):
    return dt.isoformat() if dt else None


def serialize(value):
    if isinstance(value, dict):
        return {key: serialize(item) for key, item in value.items()}
    if isinstance(value, list):
        return [serialize(item) for item in value]
    if isinstance(value, datetime):
        return iso(value)
    return value
