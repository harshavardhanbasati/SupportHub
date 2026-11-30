from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.enums import UserRole
from app.models.message import TicketMessage
from app.models.ticket import Ticket
from app.models.user import User


def serialize_message(msg: TicketMessage) -> dict:
    return {
        "id": msg.id,
        "ticket_id": msg.ticket_id,
        "author_id": msg.author_id,
        "author_name": msg.author.name if msg.author else None,
        "author_role": msg.author.role if msg.author else None,
        "body": msg.body,
        "is_internal": msg.is_internal,
        "created_at": msg.created_at,
    }


def list_ticket_messages(
    db: Session,
    ticket: Ticket,
    current_user: User,
) -> list[dict]:
    query = (
        select(TicketMessage)
        .options(joinedload(TicketMessage.author))
        .where(TicketMessage.ticket_id == ticket.id)
        .order_by(TicketMessage.created_at.asc(), TicketMessage.id.asc())
    )

    if current_user.role == UserRole.CUSTOMER:
        query = query.where(TicketMessage.is_internal.is_(False))

    rows = list(db.scalars(query).all())
    return [serialize_message(m) for m in rows]


def create_ticket_message(
    db: Session,
    ticket: Ticket,
    author: User,
    *,
    body: str,
    is_internal: bool,
) -> dict:
    if is_internal and author.role == UserRole.CUSTOMER:
        raise PermissionError("Customers cannot create internal notes")

    cleaned_body = body.strip()
    if not cleaned_body:
        raise ValueError("Message body cannot be empty")

    msg = TicketMessage(
        ticket_id=ticket.id,
        author_id=author.id,
        body=cleaned_body,
        is_internal=is_internal,
    )
    db.add(msg)
    ticket.updated_at = datetime.now(timezone.utc)
    db.commit()

    saved = db.scalar(
        select(TicketMessage)
        .options(joinedload(TicketMessage.author))
        .where(TicketMessage.id == msg.id)
    )
    return serialize_message(saved)  # type: ignore[arg-type]
