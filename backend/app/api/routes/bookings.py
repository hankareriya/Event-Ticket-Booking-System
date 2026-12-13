
from fastapi import (
    APIRouter,
    Depends,
    status
)

from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_db,
    get_current_user
)

from app.models.user import User

from app.schemas.booking import (
    BookingCreate,
    BookingResponse
)

from app.services.booking_service import (
    BookingService,
    BookingError
)

from fastapi import HTTPException


router = APIRouter(
    prefix="/api/events",
    tags=["Bookings"]
)


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def book_event(
    event_id: int,
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        result = BookingService.book_tickets(
            db=db,
            user_id=current_user.id,
            event_id=event_id,
            quantity=booking_data.tickets
        )

        return result

    except BookingError as error:

        raise HTTPException(
            status_code=error.status_code,
            detail=error.detail
        )
