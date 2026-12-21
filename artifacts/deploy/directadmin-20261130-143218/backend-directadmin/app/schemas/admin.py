from pydantic import BaseModel, ConfigDict, Field, EmailStr, field_validator
from typing import Literal
from decimal import Decimal
from urllib.parse import urlparse


class PageEdit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(max_length=200000)
    status: Literal["draft", "publish", "archived"]


class CourseEdit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=200000)
    excerpt: str = Field(default="", max_length=10000)
    hours: int | None = Field(default=None, ge=1, le=100000)
    price: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    regular_price: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    status: Literal["draft", "publish", "archived"]


class TestimonialEdit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    accessible_description: str = Field(default="", max_length=500)
    video_url: str = Field(max_length=500)
    image: str = Field(default="", max_length=500)
    position: int = Field(default=0, ge=0)
    status: Literal["draft", "publish", "archived"] = "draft"

    @field_validator("video_url")
    @classmethod
    def video(cls, value):
        if (
            value.startswith("/media/")
            and value.lower().endswith((".mp4", ".webm"))
            and ".." not in value
        ):
            return value
        parsed = urlparse(value)
        if parsed.scheme == "https" and parsed.hostname in {
            "youtube.com",
            "www.youtube.com",
            "youtu.be",
            "www.youtube-nocookie.com",
            "vimeo.com",
            "player.vimeo.com",
        }:
            return value
        raise ValueError("Use um vídeo da biblioteca, YouTube ou Vimeo.")


class MasterEdit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["neutral", "assigned"] = "neutral"
    authorized: bool = False
    name: str = Field(default="", max_length=120)
    age: int | None = Field(default=None, ge=18, le=120)
    city: str = Field(default="", max_length=120)
    email: EmailStr | None = None
    phone: str = Field(default="", max_length=30)
