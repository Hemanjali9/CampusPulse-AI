from app.repositories.base_repository import BaseRepository
from app.storage.in_memory.department_store import DEPARTMENT_STORE


class DepartmentRepository(BaseRepository):
    def get(self, item_id):
        with DEPARTMENT_STORE.lock:
            return DEPARTMENT_STORE.departments.get(item_id)

    def list(self, **filters):
        with DEPARTMENT_STORE.lock:
            departments = list(DEPARTMENT_STORE.departments.values())
        for key, value in filters.items():
            if value is not None:
                departments = [d for d in departments if d.get(key) == value]
        return departments

    def create(self, item):
        with DEPARTMENT_STORE.lock:
            DEPARTMENT_STORE.departments[item["id"]] = item
        return item

    def update(self, item_id, changes):
        with DEPARTMENT_STORE.lock:
            if item_id not in DEPARTMENT_STORE.departments:
                return None
            DEPARTMENT_STORE.departments[item_id].update(changes)
            return DEPARTMENT_STORE.departments[item_id]
