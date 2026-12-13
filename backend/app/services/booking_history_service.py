
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.event import Event
from app.models.ticket import Ticket

from app.repositories.booking_history_repository import (
    BookingHistoryRepository
)

from app.services.waitlist_promotion_service import (
    promote_waitlist_entries
)


class BookingHistoryError(Exception):

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


class BookingHistoryService:

    @staticmethod
    def get_my_bookings(db: Session, user_id: int):

        bookings = BookingHistoryRepository.get_user_bookings(
            db,
            user_id
        )

        result = []

        for booking in bookings:
            result.append({
                "id": booking.id,
                "event_id": booking.event_id,
                "tickets": booking.tickets,
                "total_price": booking.total_price,
                "status": booking.status,
                "booked_at": booking.booked_at,
                "ticket_codes": [
                    ticket.ticket_code
                    for ticket in booking.tickets_list
                ]
            })

        return result

    @staticmethod
    def cancel_booking(
        db: Session,
        booking_id: int,
        user_id: int
    ):

        try:
            booking = BookingHistoryRepository.get_user_booking(
                db,
                booking_id,
                user_id
            )

            if not booking:
                raise BookingHistoryError(
                    404,
                    "Booking not found."
                )

            if booking.status != "confirmed":
                raise BookingHistoryError(
                    400,
                    "Only confirmed bookings can be cancelled."
                )

            event = db.query(Event).filter(
                Event.id == booking.event_id
            ).first()

            if not event:
                raise BookingHistoryError(
                    404,
                    "Associated event not found."
                )

            current_time = datetime.now(timezone.utc).replace(
                tzinfo=None
            )

            if event.date_time <= current_time:
                raise BookingHistoryError(
                    400,
                    "Booking cannot be cancelled after the event has started."
                )

            updated = (
                db.query(Booking)
                .filter(
                    Booking.id == booking_id,
                    Booking.user_id == user_id,
                    Booking.status == "confirmed"
                )
                .update(
                    {"status": "cancelled"},
                    synchronize_session=False
                )
            )

            if updated == 0:
                raise BookingHistoryError(
                    400,
                    "Booking has already been cancelled."
                )

            cancelled_ticket_count = booking.tickets

            # Restore cancelled seats.
            db.query(Event).filter(
                Event.id == event.id
            ).update(
                {
                    Event.available_seats:
                        Event.available_seats + cancelled_ticket_count
                },
                synchronize_session=False
            )

            # Invalidate the cancelled tickets.
            db.query(Ticket).filter(
                Ticket.booking_id == booking_id
            ).update(
                {"status": "cancelled"},
                synchronize_session=False
            )

            db.flush()

            # Automatically promote eligible waitlist customers.
            promote_waitlist_entries(
                db,
                event.id
            )

            # Cancellation and promotions commit together.
            db.commit()

            db.expire_all()

            updated_booking = db.query(Booking).filter(
                Booking.id == booking_id
            ).first()

            return {
                "id": updated_booking.id,
                "event_id": updated_booking.event_id,
                "tickets": updated_booking.tickets,
                "total_price": updated_booking.total_price,
                "status": updated_booking.status,
                "booked_at": updated_booking.booked_at,
                "ticket_codes": [
                    ticket.ticket_code
                    for ticket in updated_booking.tickets_list
                ]
            }

        except BookingHistoryError:
            db.rollback()
            raise

        except Exception:
            db.rollback()
            raise
