from app.services.analytics_service import AnalyticsService


class AdminController:
    def __init__(self):
        self.analytics = AnalyticsService()
