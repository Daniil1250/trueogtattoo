from pydantic import BaseModel, Field, field_validator
from datetime import date, time, datetime
import re

PHONE_RE = re.compile(r'^\+?[0-9\s\-\(\)]{10,20}$')

class FeedbackIn(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=10, max_length=30)
    call_date: date
    call_time: time
    purpose: str = Field(..., min_length=2, max_length=120)
    website: str = ""

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        if not PHONE_RE.match(v):
            raise ValueError("Некорректный телефон")
        return v

    # --- ДОБАВЛЯЕМ ЭТОТ ВАЛИДАТОР ---
    @field_validator("call_time", mode="before")
    @classmethod
    def parse_time(cls, v):
        # Если пришло "14:30", превращаем в "14:30:00"
        if isinstance(v, str) and len(v) == 5:
            return v + ":00"
        return v

class FeedbackOut(BaseModel):
    id: int
    name: str
    phone: str
    call_date: date
    call_time: time
    purpose: str
    status: str
    created_at: datetime
    processed_at: datetime | None

    class Config:
        from_attributes = True

class LoginIn(BaseModel):
    login: str
    password: str

class SettingIn(BaseModel):
    value: str

class ServiceIn(BaseModel):
    title: str
    price: str
    description: str | None = ""
    sort_order: int = 0

class ServiceOut(BaseModel):
    id: int
    title: str
    price: str
    description: str | None
    sort_order: int

    class Config:
        from_attributes = True


class ParseRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=120)
    region: str = Field(default="Москва", max_length=50)
    max_pages: int = Field(default=2, ge=1, le=5)
    source: str = Field(default="yandex")  # yandex, 2gis, avito