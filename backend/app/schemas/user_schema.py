from pydantic import BaseModel, EmailStr, Field


class UpdateProfileSchema(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    department: str | None = Field(default=None, max_length=100)
    year_of_study: int | None = Field(default=None, ge=1, le=8)
