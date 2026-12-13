
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.event_repository import EventRepository


class EventService:

    @staticmethod
    def create_event(db: Session, event_data):

        if EventRepository.get_by_code(
            db, event_data.event_code
        ):
            raise ValueError("Event code already exists")

        data = event_data.model_dump()

        data["available_seats"] = data["total_seats"]

        try:
            event = EventRepository.create(db, data)

            db.commit()
            db.refresh(event)

            return event

        except IntegrityError:
            db.rollback()
            raise ValueError("Event code already exists")

    @staticmethod
    def get_upcoming_events(db: Session):

        return EventRepository.get_upcoming(db)

    @staticmethod
    def search_events(db: Session, **filters):

        return EventRepository.search(db, **filters)

    @staticmethod
    def update_event(db: Session, event_id: int, event_data):

        event = EventRepository.get_by_id(db, event_id)

        if not event:
            raise ValueError("Event not found")

        updates = event_data.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        for key, value in updates.items():
            setattr(event, key, value)

        db.commit()
        db.refresh(event)

        return event

    @staticmethod
    def delete_event(db: Session, event_id: int):

        event = EventRepository.get_by_id(db, event_id)

        if not event:
            raise ValueError("Event not found")

        # Protect all booking history, including cancelled bookings.
        if EventRepository.has_booking_history(db, event_id):
            raise ValueError(
                "Cannot delete event because booking history exists"
            )

        if EventRepository.has_waitlist_history(db, event_id):
            raise ValueError(
                "Cannot delete event because waitlist history exists"
            )

        EventRepository.delete(db, event)

        db.commit()

        return True

    @staticmethod
    def add_seats(db: Session, event_id: int, seats: int):

        if seats <= 0:
            raise ValueError("Seats must be greater than zero")

        event = EventRepository.get_by_id(db, event_id)

        if not event:
            raise ValueError("Event not found")

        EventRepository.add_seats(db, event, seats)

        db.commit()
        db.refresh(event)

        return event
