
from datetime import datetime, timezone

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


def normalize_datetime(value):
    if value is None:
        return value

    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(
            tzinfo=None
        )

    return value


class EventCreate(BaseModel):

    event_code: str = Field(
        min_length=3,
        max_length=50
    )

    name: str = Field(
        min_length=2,
        max_length=200
    )

    venue: str = Field(
        min_length=2,
        max_length=200
    )

    category: str = Field(
        min_length=2,
        max_length=100
    )

    description: str | None = None

    date_time: datetime

    ticket_price: float = Field(
        ge=0
    )

    total_seats: int = Field(
        gt=0
    )

    @field_validator("date_time")
    @classmethod
    def normalize_date(cls, value):
        return normalize_datetime(value)


class EventUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=200
    )

    venue: str | None = Field(
        default=None,
        min_length=2,
        max_length=200
    )

    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    description: str | None = None

    date_time: datetime | None = None

    ticket_price: float | None = Field(
        default=None,
        ge=0
    )

    @field_validator("date_time")
    @classmethod
    def normalize_date(cls, value):
        return normalize_datetime(value)


class AddSeatsRequest(BaseModel):

    seats: int = Field(
        gt=0
    )


class EventResponse(BaseModel):

    id: int

    event_code: str

    name: str

    venue: str

    category: str

    description: str | None

    date_time: datetime

    ticket_price: float

    total_seats: int

    available_seats: int

    model_config = ConfigDict(
        from_attributes=True
    )
