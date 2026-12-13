
from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
    Response
)

from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_db,
    get_current_user,
    get_admin_user
)

from app.schemas.event import (
    EventCreate,
    EventUpdate,
    EventResponse,
    AddSeatsRequest,
    normalize_datetime
)

from app.services.event_service import EventService


router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


# 1. CREATE EVENT - ADMIN ONLY

@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):

    try:
        return EventService.create_event(db, event_data)

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# 2. SEARCH EVENTS

@router.get(
    "/search",
    response_model=list[EventResponse]
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):
        raise HTTPException(
            status_code=400,
            detail="Minimum price cannot exceed maximum price"
        )

    if start_date is not None:
        start_date = normalize_datetime(start_date)

    if end_date is not None:
        end_date = normalize_datetime(end_date)

    if (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    return EventService.search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        min_price=min_price,
        max_price=max_price,
        start_date=start_date,
        end_date=end_date
    )


# 3. VIEW UPCOMING EVENTS

@router.get(
    "",
    response_model=list[EventResponse]
)
def get_events(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return EventService.get_upcoming_events(db)


# 4. UPDATE EVENT - ADMIN ONLY

@router.put(
    "/{event_id}",
    response_model=EventResponse
)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):

    try:
        return EventService.update_event(
            db,
            event_id,
            event_data
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


# 5. DELETE EVENT - ADMIN ONLY

@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):

    try:
        EventService.delete_event(db, event_id)

        return Response(status_code=204)

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# 6. ADD SEATS - ADMIN ONLY

@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse
)
def add_seats(
    event_id: int,
    request: AddSeatsRequest,
    db: Session = Depends(get_db),
    admin=Depends(get_admin_user)
):

    try:
        return EventService.add_seats(
            db,
            event_id,
            request.seats
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
