from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


MembershipRole = Literal[
    "founder_admin",
    "finance_manager",
    "department_manager",
    "analyst",
    "viewer",
]


class MembershipCreate(BaseModel):
    user_id: str
    role: MembershipRole = "analyst"


class MembershipRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    user_id: str
    role: MembershipRole
    created_at: datetime