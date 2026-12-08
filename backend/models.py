from datetime import date as date_type, datetime, timezone
from enum import StrEnum

from sqlmodel import Field, SQLModel


class ItemKind(StrEnum):
    pending = "pending"
    idea = "idea"
    event = "event"


class ItemStatus(StrEnum):
    inbox = "inbox"
    pending = "pending"
    done = "done"


class ItemBase(SQLModel):
    title: str = Field(min_length=1, max_length=500)
    description: str | None = None
    kind: ItemKind = ItemKind.pending
    status: ItemStatus = ItemStatus.inbox
    due_date: date_type | None = None
    expiration_date: date_type | None = None
    holiday_id: int | None = Field(default=None, foreign_key="holiday.id")
    priority: int = Field(default=0, ge=0, le=5)


class Item(ItemBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)


class ItemCreate(ItemBase):
    pass


class ItemUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    description: str | None = None
    kind: ItemKind | None = None
    status: ItemStatus | None = None
    due_date: date_type | None = None
    expiration_date: date_type | None = None
    holiday_id: int | None = None
    priority: int | None = Field(default=None, ge=0, le=5)


class HolidayBase(SQLModel):
    name: str = Field(min_length=1, max_length=300)
    date: date_type
    country_code: str = Field(default="ES", max_length=2)
    region_code: str | None = Field(default=None, max_length=20)
    global_holiday: bool = True
    source: str = "nager.date"
    is_local: bool = False
    bridge_days: int = 1
    bridge_label: str | None = None


class Holiday(HolidayBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)


class HolidayCreate(HolidayBase):
    pass


class HolidayUpdate(SQLModel):
    name: str | None = Field(default=None, min_length=1, max_length=300)
    date: date_type | None = None
    country_code: str | None = Field(default=None, max_length=2)
    region_code: str | None = Field(default=None, max_length=20)
    global_holiday: bool | None = None


class NotificationLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    sent_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    message: str
    success: bool = True
    error: str | None = None
