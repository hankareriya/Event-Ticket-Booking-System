
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TicketResponse(BaseModel):
    id: int
    booking_id: int
    ticket_code: str
    status: str
    checked_in_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class TicketDetailsResponse(BaseModel):
    id: int
    booking_id: int
    event_id: int
    event_name: str
    venue: str
    event_date: datetime
    ticket_code: str
    status: str
    checked_in_at: datetime | None = None


class TicketValidationRequest(BaseModel):
    qr_token: str


class TicketValidationResponse(BaseModel):
    valid: bool
    message: str
    ticket_code: str | None = None
    event_name: str | None = None
    checked_in_at: datetime | None = None
