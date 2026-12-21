from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, EmailStr


class LeadSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID
    csrf: str = Field(min_length=20, max_length=300)
    consent: Literal[True]
    company_website: str = Field(default="", max_length=200)
    source: str = Field(default="/", max_length=500, pattern=r"^/([^/].*)?$")
    fields: dict[str, str | int] = Field(max_length=20)


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)
