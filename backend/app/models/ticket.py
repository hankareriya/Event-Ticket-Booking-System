
from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    String,
    DateTime
)

from sqlalchemy.orm import relationship

from app.core.dependencies import Base


class Ticket(Base):

    __tablename__ = "tickets"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    booking_id = Column(
        Integer,
        ForeignKey("bookings.id"),
        nullable=False
    )

    ticket_code = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    qr_token = Column(
        String(255),
        unique=True,
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        default="valid"
    )

    checked_in_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    booking = relationship(
        "Booking",
        back_populates="tickets_list"
    )
