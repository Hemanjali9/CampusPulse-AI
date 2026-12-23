from pydantic import BaseModel, Field
from app.utils.constants import CATEGORIES


class CreateComplaintSchema(BaseModel):
    title: str = Field(min_length=5, max_length=150)
    description: str = Field(min_length=10, max_length=3000)
    category: str
    subcategory: str | None = None
    campus_building: str | None = Field(default=None, max_length=100)
    floor: str | None = Field(default=None, max_length=30)
    room_number: str | None = Field(default=None, max_length=30)
    image_references: list[str] = Field(default_factory=list)

    def category_normalized(self):
        category = self.category.upper()
        if category not in CATEGORIES:
            raise ValueError("Invalid category")
        return category
