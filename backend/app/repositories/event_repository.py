
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.booking import Booking
from app.models.waitlist import Waitlist


class EventRepository:

    @staticmethod
    def create(db: Session, event_data: dict):

        event = Event(**event_data)

        db.add(event)
        db.flush()

        return event

    @staticmethod
    def get_by_id(db: Session, event_id: int):

        return db.query(Event).filter(
            Event.id == event_id
        ).first()

    @staticmethod
    def get_by_code(db: Session, event_code: str):

        return db.query(Event).filter(
            Event.event_code == event_code
        ).first()

    @staticmethod
    def get_upcoming(db: Session):

        now = datetime.utcnow()

        return db.query(Event).filter(
            Event.date_time > now
        ).order_by(
            Event.date_time.asc()
        ).all()

    @staticmethod
    def search(
        db: Session,
        name=None,
        venue=None,
        category=None,
        min_price=None,
        max_price=None,
        start_date=None,
        end_date=None
    ):

        query = db.query(Event).filter(
            Event.date_time > datetime.utcnow()
        )

        if name:
            query = query.filter(
                Event.name.ilike(f"%{name}%")
            )

        if venue:
            query = query.filter(
                Event.venue.ilike(f"%{venue}%")
            )

        if category:
            query = query.filter(
                Event.category.ilike(f"%{category}%")
            )

        if min_price is not None:
            query = query.filter(
                Event.ticket_price >= min_price
            )

        if max_price is not None:
            query = query.filter(
                Event.ticket_price <= max_price
            )

        if start_date:
            query = query.filter(
                Event.date_time >= start_date
            )

        if end_date:
            query = query.filter(
                Event.date_time <= end_date
            )

        return query.order_by(
            Event.date_time.asc()
        ).all()

    @staticmethod
    def has_booking_history(db: Session, event_id: int):

        return db.query(Booking.id).filter(
            Booking.event_id == event_id
        ).first() is not None

    @staticmethod
    def has_waitlist_history(db: Session, event_id: int):

        return db.query(Waitlist.id).filter(
            Waitlist.event_id == event_id
        ).first() is not None

    @staticmethod
    def delete(db: Session, event: Event):

        db.delete(event)
        db.flush()

    @staticmethod
    def add_seats(db: Session, event: Event, seats: int):

        event.total_seats += seats
        event.available_seats += seats

        db.flush()

        return event
