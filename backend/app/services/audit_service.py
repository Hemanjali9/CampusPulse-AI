import logging

from app.storage.in_memory.audit_store import AUDIT_STORE
from app.utils.helpers import new_id, utc_now


logger = logging.getLogger("campuspulse.audit")


class AuditService:
    def record(self, user_id, action, resource_type, resource_id=None, metadata=None):
        event = {
            "id": new_id("AUD"),
            "user_id": user_id,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "timestamp": utc_now(),
            "metadata": metadata or {},
        }
        with AUDIT_STORE.lock:
            AUDIT_STORE.events.append(event)
        logger.info(
            "audit action=%s resource=%s/%s user=%s",
            action,
            resource_type,
            resource_id,
            user_id,
        )
        return event

    def list(self):
        with AUDIT_STORE.lock:
            return list(AUDIT_STORE.events)
