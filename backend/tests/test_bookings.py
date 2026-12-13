
import pytest

from datetime import datetime, timedelta, timezone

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


# TEST DATABASE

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


# CLIENT FIXTURE

@pytest.fixture
def client():

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():

        db = TestingSessionLocal()

        try:
            yield db

        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

    Base.metadata.drop_all(bind=test_engine)


# ACCOUNT FIXTURE

@pytest.fixture
def account(client):

    db = TestingSessionLocal()

    user = User(
        name="Booking Customer",
        email="booking@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    user_id = user.id

    db.close()

    token = create_access_token({
        "sub": str(user_id)
    })

    return {
        "user_id": user_id,
        "headers": {
            "Authorization": f"Bearer {token}"
        }
    }


# EVENT FIXTURE

@pytest.fixture
def event(client):

    db = TestingSessionLocal()

    new_event = Event(
        event_code="BOOK2027",
        name="Booking Test Conference",
        venue="Pune",
        category="conference",
        description="Booking test event",
        date_time=(
            datetime.now(timezone.utc)
            + timedelta(days=60)
        ).replace(tzinfo=None),
        ticket_price=500,
        total_seats=100,
        available_seats=100
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    event_id = new_event.id

    db.close()

    return event_id


# HELPER TO READ EVENT

def get_event_from_db(event_id):

    db = TestingSessionLocal()

    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    result = {
        "total_seats": event.total_seats,
        "available_seats": event.available_seats,
        "ticket_price": event.ticket_price
    }

    db.close()

    return result


# TEST 1: BOOK ONE TICKET

def test_book_one_ticket(client, account, event):

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": 1},
        headers=account["headers"]
    )

    assert response.status_code == 201

    data = response.json()

    assert data["tickets"] == 1
    assert data["total_price"] == 500
    assert data["status"] == "confirmed"
    assert len(data["ticket_codes"]) == 1

    inventory = get_event_from_db(event)

    assert inventory["available_seats"] == 99


# TEST 2: BOOK THREE TICKETS

def test_book_three_tickets(client, account, event):

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": 3},
        headers=account["headers"]
    )

    assert response.status_code == 201

    data = response.json()

    assert data["tickets"] == 3
    assert data["total_price"] == 1500
    assert len(data["ticket_codes"]) == 3

    inventory = get_event_from_db(event)

    assert inventory["available_seats"] == 97


# TEST 3: REJECT ZERO TICKETS

def test_book_zero_tickets(client, account, event):

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": 0},
        headers=account["headers"]
    )

    assert response.status_code == 422


# TEST 4: REJECT NEGATIVE TICKETS

def test_book_negative_tickets(client, account, event):

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": -2},
        headers=account["headers"]
    )

    assert response.status_code == 422


# TEST 5: REJECT MORE THAN AVAILABLE

def test_book_more_than_available(
    client,
    account,
    event
):

    db = TestingSessionLocal()

    stored_event = db.query(Event).filter(
        Event.id == event
    ).first()

    stored_event.available_seats = 2

    db.commit()
    db.close()

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": 3},
        headers=account["headers"]
    )

    assert response.status_code == 409

    assert response.json()["detail"] == "Insufficient seats available"

    inventory = get_event_from_db(event)

    assert inventory["available_seats"] == 2


# TEST 6: REJECT PAST EVENT

def test_book_past_event(client, account):

    db = TestingSessionLocal()

    past_event = Event(
        event_code="PASTBOOK2026",
        name="Past Conference",
        venue="Mumbai",
        category="conference",
        description="Past event",
        date_time=datetime.utcnow() - timedelta(days=10),
        ticket_price=500,
        total_seats=100,
        available_seats=100
    )

    db.add(past_event)
    db.commit()
    db.refresh(past_event)

    event_id = past_event.id

    db.close()

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=account["headers"]
    )

    assert response.status_code == 400


# TEST 7: FAILED BOOKING DOES NOT CHANGE INVENTORY

def test_failed_booking_inventory_unchanged(
    client,
    account,
    event
):

    db = TestingSessionLocal()

    stored_event = db.query(Event).filter(
        Event.id == event
    ).first()

    stored_event.available_seats = 1

    db.commit()
    db.close()

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": 5},
        headers=account["headers"]
    )

    assert response.status_code == 409

    inventory = get_event_from_db(event)

    assert inventory["available_seats"] == 1

    db = TestingSessionLocal()

    bookings_count = db.query(Booking).filter(
        Booking.event_id == event
    ).count()

    db.close()

    assert bookings_count == 0


# TEST 8: OLD BOOKING PRICE REMAINS UNCHANGED

def test_booking_price_snapshot(
    client,
    account,
    event
):

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": 2},
        headers=account["headers"]
    )

    assert response.status_code == 201

    booking_id = response.json()["id"]

    db = TestingSessionLocal()

    stored_event = db.query(Event).filter(
        Event.id == event
    ).first()

    stored_event.ticket_price = 700

    db.commit()

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    assert booking.total_price == 1000

    db.close()


# TEST 9: UNAUTHENTICATED BOOKING REJECTED

def test_unauthenticated_booking(client, event):

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": 2}
    )

    assert response.status_code == 401


# TEST 10: ONE TICKET RECORD PER BOOKED SEAT

def test_individual_tickets_generated(
    client,
    account,
    event
):

    response = client.post(
        f"/api/events/{event}/book",
        json={"tickets": 3},
        headers=account["headers"]
    )

    assert response.status_code == 201

    booking_id = response.json()["id"]

    db = TestingSessionLocal()

    tickets = db.query(Ticket).filter(
        Ticket.booking_id == booking_id
    ).all()

    assert len(tickets) == 3

    ticket_codes = [
        ticket.ticket_code
        for ticket in tickets
    ]

    qr_tokens = [
        ticket.qr_token
        for ticket in tickets
    ]

    assert len(set(ticket_codes)) == 3
    assert len(set(qr_tokens)) == 3

    assert all(
        ticket.status == "valid"
        for ticket in tickets
    )

    db.close()
