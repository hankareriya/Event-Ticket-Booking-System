
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.waitlist import Waitlist

from app.repositories.waitlist_repository import WaitlistRepository


class WaitlistError(Exception):

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


class WaitlistService:

    @staticmethod
    def join_waitlist(
        db: Session,
        user_id: int,
        event_id: int,
        tickets_requested: int
    ):

        try:
            event = db.query(Event).filter(
                Event.id == event_id
            ).first()

            if not event:
                raise WaitlistError(404, "Event not found.")

            current_time = datetime.now(timezone.utc).replace(
                tzinfo=None
            )

            if event.date_time <= current_time:
                raise WaitlistError(
                    400,
                    "Cannot join the waitlist for an event that has started."
                )

            if tickets_requested < 1 or tickets_requested > 10:
                raise WaitlistError(
                    400,
                    "You can request between 1 and 10 tickets."
                )

            if event.available_seats >= tickets_requested:
                raise WaitlistError(
                    400,
                    "Enough seats are available. Please book tickets directly."
                )

            existing_entry = (
                WaitlistRepository.get_existing_waiting_entry(
                    db,
                    user_id,
                    event_id
                )
            )

            if existing_entry:
                raise WaitlistError(
                    409,
                    "You are already on this event's waitlist."
                )

            position = WaitlistRepository.get_next_position(
                db,
                event_id
            )

            entry = Waitlist(
                user_id=user_id,
                event_id=event_id,
                tickets_requested=tickets_requested,
                position=position,
                status="waiting"
            )

            db.add(entry)
            db.commit()
            db.refresh(entry)

            return entry

        except WaitlistError:
            db.rollback()
            raise

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_my_waitlist(db: Session, user_id: int):

        return WaitlistRepository.get_user_entries(
            db,
            user_id
        )

    @staticmethod
    def leave_waitlist(
        db: Session,
        waitlist_id: int,
        user_id: int
    ):

        try:
            entry = WaitlistRepository.get_by_id(
                db,
                waitlist_id
            )

            if not entry or entry.user_id != user_id:
                raise WaitlistError(
                    404,
                    "Waitlist entry not found."
                )

            if entry.status != "waiting":
                raise WaitlistError(
                    400,
                    "Only waiting entries can be cancelled."
                )

            entry.status = "cancelled"

            db.commit()
            db.refresh(entry)

            return entry

        except WaitlistError:
            db.rollback()
            raise

        except Exception:
            db.rollback()
            raise
