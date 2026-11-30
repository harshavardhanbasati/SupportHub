from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy.orm import Session

from app.core.permissions import (
    get_current_user,
    require_agent,
)
from app.db.database import get_db
from app.models.enums import TicketPriority, TicketStatus
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.ticket import (
    TicketCreate,
    TicketDetailResponse,
    TicketListResponse,
    TicketResponse,
    TicketUpdate,
)
from app.services.ticket_service import (
    create_ticket,
    get_ticket,
    list_tickets,
    serialize_ticket,
    serialize_ticket_detail,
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
    ticket = create_ticket(
        db=db,
        customer=current_user,
        subject=payload.subject,
        description=payload.description,
        priority=payload.priority,
    )
    return serialize_ticket(ticket)


@router.get(
    "/",
    response_model=TicketListResponse,
)
def get_tickets(
    ticket_status: TicketStatus | None = Query(default=None, alias="status"),
    priority: TicketPriority | None = None,
    assignee_id: int | None = None,
    unassigned: bool | None = None,
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_tickets(
        db,
        current_user,
        status=ticket_status,
        priority=priority,
        assignee_id=assignee_id,
        unassigned=unassigned,
        search=search,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{ticket_id}",
    response_model=TicketDetailResponse,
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

    return serialize_ticket_detail(ticket)


@router.patch(
    "/{ticket_id}",
    response_model=TicketDetailResponse,
)
def edit_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    agent: User = Depends(require_agent),
):
    ticket = db.get(Ticket, ticket_id)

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
        updated = update_ticket(
            db=db,
            ticket=ticket,
            actor=agent,
            changes=changes,
        )
        return serialize_ticket_detail(updated)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )
