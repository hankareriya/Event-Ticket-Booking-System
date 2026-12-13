
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.waitlist import Waitlist


class WaitlistRepository:

    @staticmethod
    def get_by_id(db: Session, waitlist_id: int):
        return (
            db.query(Waitlist)
            .filter(Waitlist.id == waitlist_id)
            .first()
        )

    @staticmethod
    def get_user_entries(db: Session, user_id: int):
        return (
            db.query(Waitlist)
            .filter(Waitlist.user_id == user_id)
            .order_by(
                Waitlist.created_at.desc(),
                Waitlist.id.desc()
            )
            .all()
        )

    @staticmethod
    def get_existing_waiting_entry(
        db: Session,
        user_id: int,
        event_id: int
    ):
        return (
            db.query(Waitlist)
            .filter(
                Waitlist.user_id == user_id,
                Waitlist.event_id == event_id,
                Waitlist.status == "waiting"
            )
            .first()
        )

    @staticmethod
    def get_next_position(db: Session, event_id: int):
        current_position = (
            db.query(func.max(Waitlist.position))
            .filter(
                Waitlist.event_id == event_id,
                Waitlist.status == "waiting"
            )
            .scalar()
        )

        return (current_position or 0) + 1

    @staticmethod
    def get_next_eligible_entry(
        db: Session,
        event_id: int,
        available_seats: int
    ):
        return (
            db.query(Waitlist)
            .filter(
                Waitlist.event_id == event_id,
                Waitlist.status == "waiting",
                Waitlist.tickets_requested <= available_seats
            )
            .order_by(
                Waitlist.created_at.asc(),
                Waitlist.position.asc(),
                Waitlist.id.asc()
            )
            .first()
        )
