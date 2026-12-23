import threading


class ComplaintStore:
    def __init__(self):
        self.complaints = {}
        self.lock = threading.RLock()


COMPLAINT_STORE = ComplaintStore()
