
from sqlalchemy.orm import Session
from app.models.booking import Booking


class BookingHistoryRepository:

    @staticmethod
    def get_user_bookings(db: Session, user_id: int):
        return (
            db.query(Booking)
            .filter(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc())
            .all()
        )

    @staticmethod
    def get_user_booking(
        db: Session,
        booking_id: int,
        user_id: int
    ):
        return (
            db.query(Booking)
            .filter(
                Booking.id == booking_id,
                Booking.user_id == user_id
            )
            .first()
        )
