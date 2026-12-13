
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    CheckConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.dependencies import Base


class Event(Base):

    __tablename__ = "events"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    event_code = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    name = Column(
        String(200),
        nullable=False
    )

    venue = Column(
        String(200),
        nullable=False
    )

    category = Column(
        String(100),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    date_time = Column(
        DateTime(timezone=True),
        nullable=False
    )

    ticket_price = Column(
        Float,
        nullable=False
    )

    total_seats = Column(
        Integer,
        nullable=False
    )

    available_seats = Column(
        Integer,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (

        CheckConstraint(
            "ticket_price >= 0",
            name="check_ticket_price"
        ),

        CheckConstraint(
            "total_seats > 0",
            name="check_total_seats"
        ),

        CheckConstraint(
            "available_seats >= 0",
            name="check_available_seats_nonnegative"
        ),

        CheckConstraint(
            "available_seats <= total_seats",
            name="check_available_seats_max"
        ),
    )

    bookings = relationship(
        "Booking",
        back_populates="event"
    )

    waitlists = relationship(
        "Waitlist",
        back_populates="event"
    )
