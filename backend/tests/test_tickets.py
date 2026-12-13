
from datetime import datetime, timedelta

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import Base
from app.models.user import User
from app.models.event import Event
from app.models.booking import Booking
from app.models.ticket import Ticket


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


@pytest.fixture
def db():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    database = TestingSessionLocal()

    try:
        yield database
    finally:
        database.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def user(db):
    account = User(
        name="Ticket Test User",
        email="coreticket@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


@pytest.fixture
def event(db):
    new_event = Event(
        event_code="CORE-TICKET-001",
        name="Core Ticket Test Event",
        venue="Pune",
        category="Technology",
        description="Ticket generation test",
        date_time=datetime.now() + timedelta(days=30),
        ticket_price=500,
        total_seats=100,
        available_seats=100
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


def test_create_ticket(db, user, event):
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=1,
        total_price=500,
        status="confirmed"
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    ticket = Ticket(
        booking_id=booking.id,
        ticket_code="CORE-TKT-001",
        qr_token="CORE-QR-001",
        status="valid"
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    assert ticket.id is not None
    assert ticket.booking_id == booking.id
    assert ticket.status == "valid"


def test_create_multiple_tickets(db, user, event):
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=3,
        total_price=1500,
        status="confirmed"
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    tickets = [
        Ticket(
            booking_id=booking.id,
            ticket_code=f"CORE-TKT-{number}",
            qr_token=f"CORE-QR-{number}",
            status="valid"
        )
        for number in range(1, 4)
    ]

    db.add_all(tickets)
    db.commit()

    saved_tickets = db.query(Ticket).filter(
        Ticket.booking_id == booking.id
    ).all()

    assert len(saved_tickets) == 3
    assert all(ticket.status == "valid" for ticket in saved_tickets)


def test_ticket_code_must_be_unique(db, user, event):
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=2,
        total_price=1000,
        status="confirmed"
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    first_ticket = Ticket(
        booking_id=booking.id,
        ticket_code="DUPLICATE-CODE",
        qr_token="UNIQUE-QR-001",
        status="valid"
    )

    second_ticket = Ticket(
        booking_id=booking.id,
        ticket_code="DUPLICATE-CODE",
        qr_token="UNIQUE-QR-002",
        status="valid"
    )

    db.add(first_ticket)
    db.commit()

    db.add(second_ticket)

    with pytest.raises(Exception):
        db.commit()

    db.rollback()


def test_qr_token_must_be_unique(db, user, event):
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=2,
        total_price=1000,
        status="confirmed"
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    first_ticket = Ticket(
        booking_id=booking.id,
        ticket_code="UNIQUE-CODE-001",
        qr_token="DUPLICATE-QR",
        status="valid"
    )

    second_ticket = Ticket(
        booking_id=booking.id,
        ticket_code="UNIQUE-CODE-002",
        qr_token="DUPLICATE-QR",
        status="valid"
    )

    db.add(first_ticket)
    db.commit()

    db.add(second_ticket)

    with pytest.raises(Exception):
        db.commit()

    db.rollback()


def test_ticket_status_can_be_updated(db, user, event):
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=1,
        total_price=500,
        status="confirmed"
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    ticket = Ticket(
        booking_id=booking.id,
        ticket_code="STATUS-TKT-001",
        qr_token="STATUS-QR-001",
        status="valid"
    )

    db.add(ticket)
    db.commit()

    ticket.status = "checked_in"
    ticket.checked_in_at = datetime.now()

    db.commit()
    db.refresh(ticket)

    assert ticket.status == "checked_in"
    assert ticket.checked_in_at is not None
