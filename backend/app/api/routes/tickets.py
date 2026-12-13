
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_db,
    get_current_user,
    get_admin_user
)

from app.models.user import User

from app.schemas.ticket import (
    TicketDetailsResponse,
    TicketValidationRequest,
    TicketValidationResponse
)

from app.services.ticket_service import (
    TicketService,
    TicketServiceError
)


router = APIRouter(
    prefix="/api/tickets",
    tags=["Digital Tickets"]
)


@router.get(
    "/me",
    response_model=list[TicketDetailsResponse]
)
def get_my_tickets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TicketService.get_my_tickets(
        db,
        current_user.id
    )


@router.get("/{ticket_id}/qr")
def download_ticket_qr(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        ticket, booking, event = TicketService.get_ticket_for_user(
            db,
            ticket_id,
            current_user.id
        )

        if booking.status != "confirmed" or ticket.status != "valid":
            raise HTTPException(
                status_code=400,
                detail="QR code is available only for valid tickets."
            )

        image_buffer = TicketService.generate_qr_image(
            ticket.qr_token
        )

        return StreamingResponse(
            image_buffer,
            media_type="image/png",
            headers={
                "Content-Disposition":
                    f'attachment; filename="{ticket.ticket_code}.png"'
            }
        )

    except TicketServiceError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.detail
        )


@router.post(
    "/validate",
    response_model=TicketValidationResponse
)
def validate_ticket(
    request: TicketValidationRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_admin_user)
):
    try:
        return TicketService.validate_and_check_in(
            db,
            request.qr_token
        )

    except TicketServiceError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.detail
        )
