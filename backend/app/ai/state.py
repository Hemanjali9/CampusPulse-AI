from typing import TypedDict, Optional, Any


class ComplaintAIState(TypedDict, total=False):
    complaint_id: str
    title: str
    description: str
    category_hint: Optional[str]
    campus_building: Optional[str]
    classification: dict
    priority: dict
    duplicates: dict
    assignment: dict
    resolution: dict
    combined: dict
    analysis_mode: str
    errors: list[str]
