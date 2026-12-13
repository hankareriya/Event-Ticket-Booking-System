
from sqlalchemy import (
    Column, Integer, ForeignKey,
    String, DateTime, CheckConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.dependencies import Base


class Waitlist(Base):
    __tablename__ = "waitlists"

    id = Column(Integer, primary_key=True, index=True)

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

    tickets_requested = Column(Integer, nullable=False)

    position = Column(Integer, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="waiting"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint("tickets_requested > 0"),
        CheckConstraint("position > 0"),
    )

    user = relationship(
        "User",
        back_populates="waitlists"
    )

    event = relationship(
        "Event",
        back_populates="waitlists"
    )
