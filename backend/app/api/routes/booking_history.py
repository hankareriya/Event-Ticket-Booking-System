
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.booking import BookingResponse

from app.services.booking_history_service import (
    BookingHistoryService,
    BookingHistoryError
)


router = APIRouter(
    prefix="/api/bookings",
    tags=["Booking History"]
)


@router.get(
    "/me",
    response_model=list[BookingResponse]
)
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return BookingHistoryService.get_my_bookings(
        db,
        current_user.id
    )


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return BookingHistoryService.cancel_booking(
            db,
            booking_id,
            current_user.id
        )

    except BookingHistoryError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.detail
        )
