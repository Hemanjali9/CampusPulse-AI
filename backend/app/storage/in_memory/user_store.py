import threading


class UserStore:
    def __init__(self):
        self.users = {}
        self.lock = threading.RLock()


USER_STORE = UserStore()
