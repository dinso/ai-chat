from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.validation import normalize_email_value, normalize_name_value


class UserUpdateRequest(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_names(cls, value: str | None) -> str | None:
        return normalize_name_value(value) if value is not None else None

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: object) -> object:
        return normalize_email_value(value)


class UserResponse(BaseModel):
    id: UUID
    first_name: str | None
    last_name: str | None
    email: EmailStr | None
    created_at: datetime

    model_config = {"from_attributes": True}
