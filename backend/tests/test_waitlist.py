
from datetime import datetime, timedelta

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.dependencies import Base, get_db
from app.core.security import create_access_token

from app.models.user import User
from app.models.event import Event
from app.models.booking import Booking
from app.models.ticket import Ticket
from app.models.waitlist import Waitlist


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
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def user(db):
    account = User(
        name="Waitlist User",
        email="waitlist@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


@pytest.fixture
def another_user(db):
    account = User(
        name="Second User",
        email="secondwaitlist@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


@pytest.fixture
def auth_headers(user):
    token = create_access_token({
        "sub": str(user.id)
    })

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture
def event(db):
    new_event = Event(
        event_code="WAITLIST-001",
        name="Waitlist Test Event",
        venue="Pune",
        category="Technology",
        description="Waitlist test",
        date_time=datetime.now() + timedelta(days=30),
        ticket_price=500,
        total_seats=100,
        available_seats=0
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


def test_join_waitlist(
    client,
    auth_headers,
    event
):
    response = client.post(
        f"/api/events/{event.id}/waitlist",
        headers=auth_headers,
        json={"tickets_requested": 2}
    )

    assert response.status_code == 201
    assert response.json()["tickets_requested"] == 2
    assert response.json()["position"] == 1
    assert response.json()["status"] == "waiting"


def test_duplicate_waitlist_entry(
    client,
    auth_headers,
    event
):
    first = client.post(
        f"/api/events/{event.id}/waitlist",
        headers=auth_headers,
        json={"tickets_requested": 2}
    )

    second = client.post(
        f"/api/events/{event.id}/waitlist",
        headers=auth_headers,
        json={"tickets_requested": 1}
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_join_waitlist_when_seats_available(
    client,
    db,
    auth_headers,
    event
):
    event.available_seats = 5
    db.commit()

    response = client.post(
        f"/api/events/{event.id}/waitlist",
        headers=auth_headers,
        json={"tickets_requested": 2}
    )

    assert response.status_code == 400


def test_invalid_waitlist_quantity(
    client,
    auth_headers,
    event
):
    response = client.post(
        f"/api/events/{event.id}/waitlist",
        headers=auth_headers,
        json={"tickets_requested": 0}
    )

    assert response.status_code == 422


def test_get_my_waitlist(
    client,
    auth_headers,
    event
):
    client.post(
        f"/api/events/{event.id}/waitlist",
        headers=auth_headers,
        json={"tickets_requested": 2}
    )

    response = client.get(
        "/api/waitlist/me",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_leave_waitlist(
    client,
    auth_headers,
    event
):
    joined = client.post(
        f"/api/events/{event.id}/waitlist",
        headers=auth_headers,
        json={"tickets_requested": 2}
    )

    waitlist_id = joined.json()["id"]

    response = client.delete(
        f"/api/waitlist/{waitlist_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_user_cannot_leave_another_users_waitlist(
    client,
    db,
    auth_headers,
    another_user,
    event
):
    entry = Waitlist(
        user_id=another_user.id,
        event_id=event.id,
        tickets_requested=2,
        position=1,
        status="waiting"
    )

    db.add(entry)
    db.commit()
    db.refresh(entry)

    response = client.delete(
        f"/api/waitlist/{entry.id}",
        headers=auth_headers
    )

    assert response.status_code == 404


def test_automatic_waitlist_promotion_after_cancellation(
    client,
    db,
    auth_headers,
    user,
    another_user,
    event
):
    # Existing customer has a confirmed booking for 3 seats.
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

    for number in range(3):
        db.add(
            Ticket(
                booking_id=booking.id,
                ticket_code=f"CANCEL-TICKET-{number}",
                qr_token=f"CANCEL-QR-{number}",
                status="valid"
            )
        )

    # Another customer is waiting for 2 seats.
    entry = Waitlist(
        user_id=another_user.id,
        event_id=event.id,
        tickets_requested=2,
        position=1,
        status="waiting"
    )

    db.add(entry)
    db.commit()

    # Cancel the original customer's booking.
    response = client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    db.refresh(event)
    db.refresh(entry)

    # Three seats restored, two reserved for the promoted customer.
    assert event.available_seats == 1
    assert entry.status == "promoted"

    promoted_booking = db.query(Booking).filter(
        Booking.user_id == another_user.id,
        Booking.event_id == event.id
    ).first()

    assert promoted_booking is not None
    assert promoted_booking.status == "confirmed"
    assert promoted_booking.tickets == 2

    generated_tickets = db.query(Ticket).filter(
        Ticket.booking_id == promoted_booking.id
    ).all()

    assert len(generated_tickets) == 2
    assert all(ticket.status == "valid" for ticket in generated_tickets)


def test_waitlist_promotion_skips_request_that_does_not_fit(
    client,
    db,
    auth_headers,
    user,
    another_user,
    event
):
    third_user = User(
        name="Third User",
        email="thirdwaitlist@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(third_user)
    db.commit()
    db.refresh(third_user)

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

    for number in range(2):
        db.add(
            Ticket(
                booking_id=booking.id,
                ticket_code=f"SKIP-TICKET-{number}",
                qr_token=f"SKIP-QR-{number}",
                status="valid"
            )
        )

    # First customer needs 3 seats.
    first_entry = Waitlist(
        user_id=another_user.id,
        event_id=event.id,
        tickets_requested=3,
        position=1,
        status="waiting"
    )

    # Second customer needs only 1 seat.
    second_entry = Waitlist(
        user_id=third_user.id,
        event_id=event.id,
        tickets_requested=1,
        position=2,
        status="waiting"
    )

    db.add_all([first_entry, second_entry])
    db.commit()

    response = client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers=auth_headers
    )

    assert response.status_code == 200

    db.refresh(first_entry)
    db.refresh(second_entry)
    db.refresh(event)

    assert first_entry.status == "waiting"
    assert second_entry.status == "promoted"
    assert event.available_seats == 1
