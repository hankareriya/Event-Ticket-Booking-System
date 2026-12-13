
from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    Float,
    DateTime,
    String,
    CheckConstraint
)

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.dependencies import Base


class Booking(Base):

    __tablename__ = "bookings"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    event_id = Column(
        Integer,
        ForeignKey("events.id"),
        nullable=False
    )

    tickets = Column(
        Integer,
        nullable=False
    )

    total_price = Column(
        Float,
        nullable=False
    )

    booked_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        default="confirmed"
    )

    __table_args__ = (
        CheckConstraint(
            "tickets > 0",
            name="check_booking_tickets"
        ),
        CheckConstraint(
            "total_price >= 0",
            name="check_booking_price"
        ),
    )

    user = relationship(
        "User",
        back_populates="bookings"
    )

    event = relationship(
        "Event",
        back_populates="bookings"
    )

    tickets_list = relationship(
        "Ticket",
        back_populates="booking"
    )
