
from datetime import datetime, timezone
import secrets

from sqlalchemy.orm import Session

from app.repositories.booking_repository import BookingRepository


class BookingError(Exception):

    def __init__(self, status_code: int, detail: str):

        self.status_code = status_code
        self.detail = detail

        super().__init__(detail)


class BookingService:

    @staticmethod
    def book_tickets(
        db: Session,
        user_id: int,
        event_id: int,
        quantity: int
    ):

        try:

            # 1. Find event

            event = BookingRepository.get_event(
                db,
                event_id
            )

            if not event:
                raise BookingError(
                    404,
                    "Event not found"
                )

            # 2. Check event date

            current_time = datetime.now(timezone.utc).replace(
                tzinfo=None
            )

            if event.date_time <= current_time:
                raise BookingError(
                    400,
                    "Cannot book tickets for a past or started event"
                )

            # 3. Validate quantity

            if quantity <= 0:
                raise BookingError(
                    400,
                    "Ticket quantity must be at least one"
                )

            if quantity > 10:
                raise BookingError(
                    400,
                    "Maximum 10 tickets can be booked per request"
                )

            # 4. Calculate price before inventory update

            ticket_price = event.ticket_price

            total_price = round(
                ticket_price * quantity,
                2
            )

            # 5. Atomically reserve seats

            updated_rows = BookingRepository.reserve_seats(
                db,
                event_id,
                quantity,
                current_time
            )

            if updated_rows == 0:

                db.rollback()

                raise BookingError(
                    409,
                    "Insufficient seats available"
                )

            # 6. Create booking

            booking = BookingRepository.create_booking(
                db=db,
                user_id=user_id,
                event_id=event_id,
                quantity=quantity,
                total_price=total_price
            )

            # 7. Generate individual ticket records

            ticket_records = []

            for _ in range(quantity):

                ticket_code = (
                    "INC-TKT-"
                    + secrets.token_hex(6).upper()
                )

                qr_token = secrets.token_urlsafe(32)

                ticket_records.append({
                    "ticket_code": ticket_code,
                    "qr_token": qr_token
                })

            tickets = BookingRepository.create_tickets(
                db,
                booking.id,
                ticket_records
            )

            # 8. Commit all operations together

            db.commit()

            db.refresh(booking)

            return {
                "id": booking.id,
                "event_id": booking.event_id,
                "tickets": booking.tickets,
                "total_price": booking.total_price,
                "status": booking.status,
                "booked_at": booking.booked_at,
                "ticket_codes": [
                    ticket.ticket_code
                    for ticket in tickets
                ]
            }

        except BookingError:
            db.rollback()
            raise

        except Exception:
            db.rollback()
            raise
