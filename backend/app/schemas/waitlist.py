
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class WaitlistCreate(BaseModel):
    tickets_requested: int = Field(gt=0, le=10)


class WaitlistResponse(BaseModel):
    id: int
    event_id: int
    tickets_requested: int
    position: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
