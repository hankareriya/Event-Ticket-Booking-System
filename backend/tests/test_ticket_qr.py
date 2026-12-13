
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
        name="Ticket User",
        email="ticketuser@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


@pytest.fixture
def admin(db):
    account = User(
        name="Ticket Admin",
        email="ticketadmin@example.com",
        password_hash="test_hash",
        role="admin"
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


@pytest.fixture
def event(db):
    new_event = Event(
        event_code="QR-EVENT-001",
        name="QR Test Event",
        venue="Pune",
        category="Technology",
        description="QR ticket testing",
        date_time=datetime.now() + timedelta(days=30),
        ticket_price=500,
        total_seats=100,
        available_seats=99
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


@pytest.fixture
def booking(db, user, event):
    new_booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=1,
        total_price=500,
        status="confirmed"
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return new_booking


@pytest.fixture
def ticket(db, booking):
    new_ticket = Ticket(
        booking_id=booking.id,
        ticket_code="INC-TKT-QR-001",
        qr_token="unique-test-qr-token",
        status="valid"
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return new_ticket


@pytest.fixture
def user_headers(user):
    token = create_access_token({
        "sub": str(user.id)
    })

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture
def admin_headers(admin):
    token = create_access_token({
        "sub": str(admin.id)
    })

    return {
        "Authorization": f"Bearer {token}"
    }


def test_get_my_tickets(
    client,
    user_headers,
    ticket
):
    response = client.get(
        "/api/tickets/me",
        headers=user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["ticket_code"] == "INC-TKT-QR-001"


def test_download_ticket_qr(
    client,
    user_headers,
    ticket
):
    response = client.get(
        f"/api/tickets/{ticket.id}/qr",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content.startswith(b"\x89PNG")


def test_user_cannot_download_another_users_qr(
    client,
    db,
    user_headers,
    ticket
):
    another_user = User(
        name="Another User",
        email="anotherqr@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(another_user)
    db.commit()
    db.refresh(another_user)

    another_booking = Booking(
        user_id=another_user.id,
        event_id=ticket.booking.event_id,
        tickets=1,
        total_price=500,
        status="confirmed"
    )

    db.add(another_booking)
    db.commit()
    db.refresh(another_booking)

    another_ticket = Ticket(
        booking_id=another_booking.id,
        ticket_code="OTHER-USER-TICKET",
        qr_token="another-user-qr-token",
        status="valid"
    )

    db.add(another_ticket)
    db.commit()
    db.refresh(another_ticket)

    response = client.get(
        f"/api/tickets/{another_ticket.id}/qr",
        headers=user_headers
    )

    assert response.status_code == 404


def test_admin_can_validate_ticket(
    client,
    db,
    admin_headers,
    ticket
):
    response = client.post(
        "/api/tickets/validate",
        headers=admin_headers,
        json={"qr_token": "unique-test-qr-token"}
    )

    assert response.status_code == 200
    assert response.json()["valid"] is True

    db.refresh(ticket)
    assert ticket.status == "checked_in"
    assert ticket.checked_in_at is not None


def test_customer_cannot_validate_ticket(
    client,
    user_headers,
    ticket
):
    response = client.post(
        "/api/tickets/validate",
        headers=user_headers,
        json={"qr_token": "unique-test-qr-token"}
    )

    assert response.status_code == 403


def test_invalid_qr_token(
    client,
    admin_headers
):
    response = client.post(
        "/api/tickets/validate",
        headers=admin_headers,
        json={"qr_token": "invalid-qr-token"}
    )

    assert response.status_code == 404


def test_ticket_cannot_be_checked_in_twice(
    client,
    admin_headers,
    ticket
):
    first = client.post(
        "/api/tickets/validate",
        headers=admin_headers,
        json={"qr_token": "unique-test-qr-token"}
    )

    second = client.post(
        "/api/tickets/validate",
        headers=admin_headers,
        json={"qr_token": "unique-test-qr-token"}
    )

    assert first.status_code == 200
    assert second.status_code == 409


def test_cancelled_ticket_cannot_be_validated(
    client,
    db,
    admin_headers,
    booking,
    ticket
):
    booking.status = "cancelled"
    ticket.status = "cancelled"
    db.commit()

    response = client.post(
        "/api/tickets/validate",
        headers=admin_headers,
        json={"qr_token": "unique-test-qr-token"}
    )

    assert response.status_code == 400


def test_qr_endpoint_requires_authentication(
    client,
    ticket
):
    response = client.get(
        f"/api/tickets/{ticket.id}/qr"
    )

    assert response.status_code in (401, 403)
