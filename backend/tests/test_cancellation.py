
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


TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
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
def account(db):
    user = User(
        name="Test User",
        email="cancellation@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@pytest.fixture
def another_account(db):
    user = User(
        name="Another User",
        email="another@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@pytest.fixture
def event(db):
    new_event = Event(
        event_code="CANCEL-001",
        name="Cancellation Test Event",
        venue="Pune",
        category="Technology",
        description="Test event",
        date_time=datetime.now() + timedelta(days=30),
        ticket_price=500,
        total_seats=100,
        available_seats=97
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


@pytest.fixture
def booking(db, account, event):
    new_booking = Booking(
        user_id=account.id,
        event_id=event.id,
        tickets=3,
        total_price=1500,
        status="confirmed"
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    for number in range(3):
        db.add(
            Ticket(
                booking_id=new_booking.id,
                ticket_code=f"TEST-TICKET-{number}",
                qr_token=f"TEST-QR-{number}",
                status="valid"
            )
        )

    db.commit()
    db.refresh(new_booking)

    return new_booking


@pytest.fixture
def auth_headers(account):
    token = create_access_token({
        "sub": str(account.id)
    })

    return {
        "Authorization": f"Bearer {token}"
    }


def test_get_my_bookings(client, auth_headers, booking):
    response = client.get(
        "/api/bookings/me",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == booking.id
    assert response.json()[0]["tickets"] == 3


def test_cancel_booking_success(
    client,
    db,
    auth_headers,
    booking,
    event
):
    response = client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    db.refresh(event)
    assert event.available_seats == 100

    tickets = db.query(Ticket).filter(
        Ticket.booking_id == booking.id
    ).all()

    assert len(tickets) == 3
    assert all(ticket.status == "cancelled" for ticket in tickets)


def test_cancel_booking_twice(
    client,
    auth_headers,
    booking
):
    first_response = client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers=auth_headers
    )

    second_response = client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers=auth_headers
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


def test_user_cannot_cancel_another_users_booking(
    client,
    db,
    another_account,
    booking
):
    token = create_access_token({
        "sub": str(another_account.id)
    })

    headers = {
        "Authorization": f"Bearer {token}"
    }

    response = client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers=headers
    )

    assert response.status_code == 404

    db.refresh(booking)
    assert booking.status == "confirmed"


def test_cancel_nonexistent_booking(
    client,
    auth_headers
):
    response = client.post(
        "/api/bookings/99999/cancel",
        headers=auth_headers
    )

    assert response.status_code == 404


def test_cancel_booking_after_event_started(
    client,
    db,
    auth_headers,
    booking,
    event
):
    event.date_time = datetime.now() - timedelta(days=1)
    db.commit()

    response = client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers=auth_headers
    )

    assert response.status_code == 400

    db.refresh(booking)
    db.refresh(event)

    assert booking.status == "confirmed"
    assert event.available_seats == 97


def test_cancel_booking_without_authentication(
    client,
    booking
):
    response = client.post(
        f"/api/bookings/{booking.id}/cancel"
    )

    assert response.status_code in (401, 403)


def test_cancelled_booking_does_not_appear_as_confirmed(
    client,
    auth_headers,
    booking
):
    client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers=auth_headers
    )

    response = client.get(
        "/api/bookings/me",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()[0]["status"] == "cancelled"
