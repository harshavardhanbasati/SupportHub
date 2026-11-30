
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session
from app.models.ticket import Ticket
from app.core.permissions import (
    get_current_user,
    require_agent,
)
from app.db.database import get_db
from app.models.user import User
from app.models.enums import UserRole
from app.schemas.ticket import (
    TicketCreate,
    TicketUpdate,
    TicketResponse,
)
from app.services.ticket_service import (
    create_ticket,
    get_ticket,
    list_tickets,
    update_ticket,
)


router = APIRouter(prefix="/tickets", tags=["Tickets"])



@router.post(
    "/",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_ticket(
        db=db,
        customer=current_user,
        subject=payload.subject,
        description=payload.description,
        priority=payload.priority,
    )


@router.get(
    "/",
    response_model=list[TicketResponse],
)
def get_tickets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_tickets(db, current_user)


@router.get(
    "/{ticket_id}",
    response_model=TicketResponse,
)
def ticket_details(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket(db, ticket_id, current_user)

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    return ticket


@router.patch(
    "/{ticket_id}",
    response_model=TicketResponse,
)
def edit_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    agent: User = Depends(require_agent),
):
    ticket = db.get(
        __import__("app.models.ticket", fromlist=["Ticket"]).Ticket,
        ticket_id,
    )

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    changes = payload.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=400,
            detail="No changes supplied",
        )

    try:
        return update_ticket(
            db=db,
            ticket=ticket,
            actor=agent,
            changes=changes,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )
