from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class OrganizationCreate(BaseModel):
    """Fields accepted when creating an organization."""

    name: str = Field(min_length=2, max_length=200)
    legal_name: str | None = Field(default=None, max_length=250)
    industry: str | None = Field(default=None, max_length=100)
    employee_count: int | None = Field(default=None, ge=0)
    base_currency: str = Field(default="INR", min_length=3, max_length=3)

    @field_validator("base_currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        value = value.upper()

        if not value.isalpha():
            raise ValueError("Currency must contain three letters.")

        return value


class OrganizationRead(BaseModel):
    """Fields returned when an organization is retrieved."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    legal_name: str | None
    industry: str | None
    employee_count: int | None
    base_currency: str
    created_at: datetime
    updated_at: datetime