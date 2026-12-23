from app.repositories.base_repository import BaseRepository
from app.storage.in_memory.complaint_store import COMPLAINT_STORE


class ComplaintRepository(BaseRepository):
    def get(self, item_id):
        with COMPLAINT_STORE.lock:
            return COMPLAINT_STORE.complaints.get(item_id)

    def list(self, **filters):
        with COMPLAINT_STORE.lock:
            complaints = list(COMPLAINT_STORE.complaints.values())
        for key, value in filters.items():
            if value is not None:
                complaints = [c for c in complaints if c.get(key) == value]
        return complaints

    def create(self, item):
        with COMPLAINT_STORE.lock:
            COMPLAINT_STORE.complaints[item["id"]] = item
        return item

    def update(self, item_id, changes):
        with COMPLAINT_STORE.lock:
            if item_id not in COMPLAINT_STORE.complaints:
                return None
            COMPLAINT_STORE.complaints[item_id].update(changes)
            return COMPLAINT_STORE.complaints[item_id]
