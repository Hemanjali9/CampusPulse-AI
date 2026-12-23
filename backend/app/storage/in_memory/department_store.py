import threading


class DepartmentStore:
    def __init__(self):
        self.departments = {}
        self.lock = threading.RLock()


DEPARTMENT_STORE = DepartmentStore()
