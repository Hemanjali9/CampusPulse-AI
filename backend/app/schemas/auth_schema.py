from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


class RegisterSchema(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    student_id: str = Field(min_length=3, max_length=30)
    department: str = Field(min_length=1, max_length=100)
    year_of_study: int = Field(ge=1, le=8)
    phone: str | None = Field(default=None, max_length=20)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class LoginSchema(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class GoogleLoginSchema(BaseModel):
    credential: str = Field(min_length=1)


class ChangePasswordSchema(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)
