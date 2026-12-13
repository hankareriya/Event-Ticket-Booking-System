
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.user import User

from app.schemas.waitlist import (
    WaitlistCreate,
    WaitlistResponse
)

from app.services.waitlist_service import (
    WaitlistService,
    WaitlistError
)


router = APIRouter(
    prefix="/api",
    tags=["Waitlist"]
)


@router.post(
    "/events/{event_id}/waitlist",
    response_model=WaitlistResponse,
    status_code=status.HTTP_201_CREATED
)
def join_waitlist(
    event_id: int,
    request: WaitlistCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return WaitlistService.join_waitlist(
            db=db,
            user_id=current_user.id,
            event_id=event_id,
            tickets_requested=request.tickets_requested
        )

    except WaitlistError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.detail
        )


@router.get(
    "/waitlist/me",
    response_model=list[WaitlistResponse]
)
def get_my_waitlist(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return WaitlistService.get_my_waitlist(
        db,
        current_user.id
    )


@router.delete(
    "/waitlist/{waitlist_id}",
    response_model=WaitlistResponse
)
def leave_waitlist(
    waitlist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return WaitlistService.leave_waitlist(
            db,
            waitlist_id,
            current_user.id
        )

    except WaitlistError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.detail
        )
