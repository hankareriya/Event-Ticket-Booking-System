
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.booking import Booking
from app.models.ticket import Ticket


class BookingRepository:

    @staticmethod
    def get_event(db: Session, event_id: int):

        return db.query(Event).filter(
            Event.id == event_id
        ).first()

    @staticmethod
    def reserve_seats(
        db: Session,
        event_id: int,
        quantity: int,
        current_time: datetime
    ):

        # Atomic conditional inventory update.
        # Seats cannot become negative, even if two
        # customers attempt to book simultaneously.

        result = db.query(Event).filter(
            Event.id == event_id,
            Event.available_seats >= quantity,
            Event.date_time > current_time
        ).update(
            {
                Event.available_seats:
                    Event.available_seats - quantity
            },
            synchronize_session=False
        )

        return result

    @staticmethod
    def create_booking(
        db: Session,
        user_id: int,
        event_id: int,
        quantity: int,
        total_price: float
    ):

        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=quantity,
            total_price=total_price,
            status="confirmed"
        )

        db.add(booking)
        db.flush()

        return booking

    @staticmethod
    def create_tickets(
        db: Session,
        booking_id: int,
        ticket_records: list
    ):

        records = []

        for ticket_data in ticket_records:

            ticket = Ticket(
                booking_id=booking_id,
                ticket_code=ticket_data["ticket_code"],
                qr_token=ticket_data["qr_token"],
                status="valid"
            )

            records.append(ticket)

        db.add_all(records)
        db.flush()

        return records
