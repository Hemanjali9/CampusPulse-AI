from app.services.analytics_service import AnalyticsService
from app.storage.repository_factory import RepositoryFactory
from app.utils.helpers import utc_now


def test_real_empty_analytics():
    result = AnalyticsService().dashboard()
    assert result["total_complaints"] == 0
    assert result["resolved_complaints"] == 0
    assert result["pending_complaints"] == 0
