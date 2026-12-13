
import secrets

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.event import Event
from app.models.ticket import Ticket
from app.models.waitlist import Waitlist

from app.repositories.waitlist_repository import WaitlistRepository


def promote_waitlist_entries(
    db: Session,
    event_id: int
):
    """
    Promote eligible waitlist entries using seats available
    after a booking cancellation.

    This function does not commit. The caller controls the
    transaction so cancellation and promotion are atomic.
    """

    promoted_entries = []

    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not event:
        return promoted_entries

    while True:

        # Read the current seat count from the database.
        available_seats = (
            db.query(Event.available_seats)
            .filter(Event.id == event_id)
            .scalar()
        )

        if available_seats is None or available_seats <= 0:
            break

        entry = WaitlistRepository.get_next_eligible_entry(
            db,
            event_id,
            available_seats
        )

        if not entry:
            break

        requested = entry.tickets_requested

        # Atomically reserve seats for this waitlist customer.
        updated = (
            db.query(Event)
            .filter(
                Event.id == event_id,
                Event.available_seats >= requested
            )
            .update(
                {
                    Event.available_seats:
                        Event.available_seats - requested
                },
                synchronize_session=False
            )
        )

        if updated == 0:
            break

        total_price = round(
            float(event.ticket_price) * requested,
            2
        )

        # Create the confirmed booking.
        booking = Booking(
            user_id=entry.user_id,
            event_id=event_id,
            tickets=requested,
            total_price=total_price,
            status="confirmed"
        )

        db.add(booking)
        db.flush()

        # Generate one ticket for each requested seat.
        for _ in range(requested):

            ticket = Ticket(
                booking_id=booking.id,
                ticket_code=(
                    "INC-TKT-" +
                    secrets.token_hex(6).upper()
                ),
                qr_token=secrets.token_urlsafe(32),
                status="valid"
            )

            db.add(ticket)

        # Mark this waitlist entry as promoted.
        entry.status = "promoted"

        db.flush()

        promoted_entries.append({
            "waitlist_id": entry.id,
            "booking_id": booking.id,
            "user_id": entry.user_id,
            "tickets": requested
        })

    return promoted_entries
