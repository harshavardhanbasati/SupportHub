from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.message import MessageCreate, MessageResponse
from app.services.message_service import (
    create_ticket_message,
    list_ticket_messages,
)
from app.services.ticket_service import get_ticket


router = APIRouter(prefix="/tickets/{ticket_id}/messages", tags=["Messages"])


@router.get("/", response_model=list[MessageResponse])
def get_messages(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket(db, ticket_id, current_user)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return list_ticket_messages(db, ticket, current_user)


@router.post(
    "/",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
def post_message(
    ticket_id: int,
    payload: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket(db, ticket_id, current_user)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    try:
        return create_ticket_message(
            db=db,
            ticket=ticket,
            author=current_user,
            body=payload.body,
            is_internal=payload.is_internal,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
