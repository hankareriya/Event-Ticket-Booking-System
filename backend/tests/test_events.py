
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


# USER AND ADMIN FIXTURE

@pytest.fixture
def accounts(client):

    db = TestingSessionLocal()

    admin = User(
        name="Admin",
        email="admin@example.com",
        password_hash="test_hash",
        role="admin"
    )

    user = User(
        name="Customer",
        email="customer@example.com",
        password_hash="test_hash",
        role="user"
    )

    db.add_all([admin, user])
    db.commit()

    db.refresh(admin)
    db.refresh(user)

    admin_token = create_access_token({
        "sub": str(admin.id)
    })

    user_token = create_access_token({
        "sub": str(user.id)
    })

    result = {
        "admin": admin,
        "user": user,
        "admin_headers": {
            "Authorization": f"Bearer {admin_token}"
        },
        "user_headers": {
            "Authorization": f"Bearer {user_token}"
        }
    }

    db.close()

    return result


# EVENT REQUEST DATA

@pytest.fixture
def event_payload():

    return {
        "event_code": "TECH2027",
        "name": "Tech Conference 2027",
        "venue": "Pune",
        "category": "conference",
        "description": "Technology conference",
        "date_time": (
            datetime.now(timezone.utc)
            + timedelta(days=60)
        ).replace(tzinfo=None).isoformat(),
        "ticket_price": 500,
        "total_seats": 100
    }


# HELPER

def create_test_event(client, accounts, event_payload):

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=accounts["admin_headers"]
    )

    assert response.status_code == 201

    return response.json()


# TEST 1: CREATE EVENT

def test_create_event(client, accounts, event_payload):

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=accounts["admin_headers"]
    )

    assert response.status_code == 201

    data = response.json()

    assert data["event_code"] == "TECH2027"
    assert data["total_seats"] == 100
    assert data["available_seats"] == 100


# TEST 2: DUPLICATE EVENT CODE

def test_duplicate_event_code(
    client,
    accounts,
    event_payload
):

    create_test_event(
        client,
        accounts,
        event_payload
    )

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=accounts["admin_headers"]
    )

    assert response.status_code == 409


# TEST 3: EVENT SEARCH

def test_event_search(
    client,
    accounts,
    event_payload
):

    create_test_event(
        client,
        accounts,
        event_payload
    )

    response = client.get(
        "/api/events/search?name=Tech&venue=Pune",
        headers=accounts["user_headers"]
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Tech Conference 2027"


# TEST 4: PAST EVENTS EXCLUDED

def test_past_events_excluded(
    client,
    accounts
):

    db = TestingSessionLocal()

    past_event = Event(
        event_code="PAST2026",
        name="Old Conference",
        venue="Mumbai",
        category="conference",
        description="Past event",
        date_time=datetime.now(timezone.utc).replace(
            tzinfo=None
        ) - timedelta(days=10),
        ticket_price=300,
        total_seats=100,
        available_seats=100
    )

    db.add(past_event)
    db.commit()
    db.close()

    response = client.get(
        "/api/events",
        headers=accounts["user_headers"]
    )

    assert response.status_code == 200

    codes = [
        event["event_code"]
        for event in response.json()
    ]

    assert "PAST2026" not in codes


# TEST 5: UPDATE EVENT

def test_update_event(
    client,
    accounts,
    event_payload
):

    event = create_test_event(
        client,
        accounts,
        event_payload
    )

    response = client.put(
        f"/api/events/{event['id']}",
        json={
            "name": "Updated Tech Conference",
            "ticket_price": 700
        },
        headers=accounts["admin_headers"]
    )

    assert response.status_code == 200

    assert response.json()["name"] == "Updated Tech Conference"
    assert response.json()["ticket_price"] == 700
    assert response.json()["total_seats"] == 100


# TEST 6: DELETE EVENT

def test_delete_event(
    client,
    accounts,
    event_payload
):

    event = create_test_event(
        client,
        accounts,
        event_payload
    )

    response = client.delete(
        f"/api/events/{event['id']}",
        headers=accounts["admin_headers"]
    )

    assert response.status_code == 204


# TEST 7: ADD SEATS

def test_add_seats(
    client,
    accounts,
    event_payload
):

    event = create_test_event(
        client,
        accounts,
        event_payload
    )

    db = TestingSessionLocal()

    stored_event = db.query(Event).filter(
        Event.id == event["id"]
    ).first()

    stored_event.available_seats = 80

    db.commit()
    db.close()

    response = client.post(
        f"/api/events/{event['id']}/add-seats",
        json={"seats": 50},
        headers=accounts["admin_headers"]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_seats"] == 150
    assert data["available_seats"] == 130


# TEST 8: NORMAL USER CANNOT CREATE EVENT

def test_normal_user_cannot_manage_events(
    client,
    accounts,
    event_payload
):

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=accounts["user_headers"]
    )

    assert response.status_code == 403


# TEST 9: CANNOT DELETE EVENT WITH CONFIRMED BOOKINGS

def test_cannot_delete_event_with_confirmed_booking(
    client,
    accounts,
    event_payload
):

    event = create_test_event(
        client,
        accounts,
        event_payload
    )

    db = TestingSessionLocal()

    booking = Booking(
        user_id=accounts["user"].id,
        event_id=event["id"],
        tickets=2,
        total_price=1000,
        status="confirmed"
    )

    db.add(booking)
    db.commit()
    db.close()

    response = client.delete(
        f"/api/events/{event['id']}",
        headers=accounts["admin_headers"]
    )

    assert response.status_code == 409

    assert "booking history" in response.json()["detail"]
