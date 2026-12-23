import threading


class AuditStore:
    def __init__(self):
        self.events = []
        self.lock = threading.RLock()


AUDIT_STORE = AuditStore()
