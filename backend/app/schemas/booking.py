
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class BookingCreate(BaseModel):

    tickets: int = Field(
        gt=0,
        le=10
    )


class BookingResponse(BaseModel):

    id: int

    event_id: int

    tickets: int

    total_price: float

    status: str

    booked_at: datetime

    ticket_codes: list[str] = []

    model_config = ConfigDict(
        from_attributes=True
    )
