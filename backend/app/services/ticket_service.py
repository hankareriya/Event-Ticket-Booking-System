
from datetime import datetime, timezone
from io import BytesIO

import qrcode

from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.booking import Booking
from app.models.event import Event


class TicketServiceError(Exception):

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


class TicketService:

    @staticmethod
    def get_my_tickets(db: Session, user_id: int):

        records = (
            db.query(Ticket, Booking, Event)
            .join(Booking, Ticket.booking_id == Booking.id)
            .join(Event, Booking.event_id == Event.id)
            .filter(Booking.user_id == user_id)
            .order_by(Ticket.id.desc())
            .all()
        )

        result = []

        for ticket, booking, event in records:
            result.append({
                "id": ticket.id,
                "booking_id": booking.id,
                "event_id": event.id,
                "event_name": event.name,
                "venue": event.venue,
                "event_date": event.date_time,
                "ticket_code": ticket.ticket_code,
                "status": ticket.status,
                "checked_in_at": ticket.checked_in_at
            })

        return result

    @staticmethod
    def get_ticket_for_user(
        db: Session,
        ticket_id: int,
        user_id: int
    ):

        record = (
            db.query(Ticket, Booking, Event)
            .join(Booking, Ticket.booking_id == Booking.id)
            .join(Event, Booking.event_id == Event.id)
            .filter(
                Ticket.id == ticket_id,
                Booking.user_id == user_id
            )
            .first()
        )

        if not record:
            raise TicketServiceError(
                404,
                "Ticket not found."
            )

        return record

    @staticmethod
    def generate_qr_image(qr_token: str):

        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4
        )

        qr.add_data(qr_token)
        qr.make(fit=True)

        image = qr.make_image(
            fill_color="black",
            back_color="white"
        )

        image_buffer = BytesIO()
        image.save(image_buffer, format="PNG")
        image_buffer.seek(0)

        return image_buffer

    @staticmethod
    def validate_and_check_in(
        db: Session,
        qr_token: str
    ):

        try:
            record = (
                db.query(Ticket, Booking, Event)
                .join(Booking, Ticket.booking_id == Booking.id)
                .join(Event, Booking.event_id == Event.id)
                .filter(Ticket.qr_token == qr_token)
                .first()
            )

            if not record:
                raise TicketServiceError(
                    404,
                    "Invalid ticket QR code."
                )

            ticket, booking, event = record

            if booking.status != "confirmed":
                raise TicketServiceError(
                    400,
                    "This ticket belongs to a cancelled booking."
                )

            if ticket.status == "cancelled":
                raise TicketServiceError(
                    400,
                    "This ticket has been cancelled."
                )

            if ticket.status == "checked_in":
                raise TicketServiceError(
                    409,
                    "This ticket has already been used."
                )

            if ticket.status != "valid":
                raise TicketServiceError(
                    400,
                    "This ticket is not valid."
                )

            current_time = datetime.now(timezone.utc).replace(
                tzinfo=None
            )

            # Conditional update prevents the same ticket
            # from being checked in more than once.
            updated = (
                db.query(Ticket)
                .filter(
                    Ticket.id == ticket.id,
                    Ticket.status == "valid"
                )
                .update(
                    {
                        "status": "checked_in",
                        "checked_in_at": current_time
                    },
                    synchronize_session=False
                )
            )

            if updated == 0:
                raise TicketServiceError(
                    409,
                    "This ticket has already been used."
                )

            db.commit()

            return {
                "valid": True,
                "message": "Ticket successfully validated. Entry allowed.",
                "ticket_code": ticket.ticket_code,
                "event_name": event.name,
                "checked_in_at": current_time
            }

        except TicketServiceError:
            db.rollback()
            raise

        except Exception:
            db.rollback()
            raise
