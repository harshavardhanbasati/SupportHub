from datetime import datetime, timezone
import math

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.enums import TicketPriority, TicketStatus, UserRole
from app.models.ticket import Ticket
from app.models.ticket_history import TicketAssignmentHistory, TicketStatusHistory
from app.models.user import User


def serialize_ticket(ticket: Ticket) -> dict:
    return {
        "id": ticket.id,
        "subject": ticket.subject,
        "description": ticket.description,
        "status": ticket.status,
        "priority": ticket.priority,
        "customer_id": ticket.customer_id,
        "customer_name": ticket.customer.name if ticket.customer else None,
        "customer_email": ticket.customer.email if ticket.customer else None,
        "assignee_id": ticket.assignee_id,
        "assignee_name": ticket.assignee.name if ticket.assignee else None,
        "created_at": ticket.created_at,
        "updated_at": ticket.updated_at,
    }


def serialize_ticket_detail(ticket: Ticket) -> dict:
    data = serialize_ticket(ticket)
    data["status_history"] = [
        {
            "id": h.id,
            "ticket_id": h.ticket_id,
            "changed_by": h.changed_by,
            "actor_name": h.actor.name if h.actor else None,
            "old_status": h.old_status,
            "new_status": h.new_status,
            "created_at": h.created_at,
        }
        for h in sorted(ticket.status_history, key=lambda x: (x.created_at, x.id))
    ]
    data["assignment_history"] = [
        {
            "id": h.id,
            "ticket_id": h.ticket_id,
            "changed_by": h.changed_by,
            "actor_name": h.actor.name if h.actor else None,
            "old_assignee_id": h.old_assignee_id,
            "old_assignee_name": h.old_assignee.name if h.old_assignee else None,
            "new_assignee_id": h.new_assignee_id,
            "new_assignee_name": h.new_assignee.name if h.new_assignee else None,
            "created_at": h.created_at,
        }
        for h in sorted(ticket.assignment_history, key=lambda x: (x.created_at, x.id))
    ]
    return data


def create_ticket(
    db: Session,
    customer: User,
    subject: str,
    description: str,
    priority: TicketPriority,
) -> Ticket:
    ticket = Ticket(
        subject=subject.strip(),
        description=description.strip(),
        priority=priority,
        customer_id=customer.id,
        status=TicketStatus.OPEN,
    )

    db.add(ticket)
    db.flush()

    db.add(
        TicketStatusHistory(
            ticket_id=ticket.id,
            changed_by=customer.id,
            old_status="",
            new_status=TicketStatus.OPEN.value,
        )
    )

    db.commit()
    return get_ticket(db, ticket.id, customer)  # type: ignore[return-value]


def get_ticket(
    db: Session,
    ticket_id: int,
    current_user: User,
) -> Ticket | None:
    ticket = db.scalar(
        select(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.assignee),
            joinedload(Ticket.status_history).joinedload(TicketStatusHistory.actor),
            joinedload(Ticket.assignment_history).joinedload(TicketAssignmentHistory.actor),
            joinedload(Ticket.assignment_history).joinedload(TicketAssignmentHistory.old_assignee),
            joinedload(Ticket.assignment_history).joinedload(TicketAssignmentHistory.new_assignee),
        )
        .where(Ticket.id == ticket_id)
    )

    if not ticket:
        return None

    if (
        current_user.role == UserRole.CUSTOMER
        and ticket.customer_id != current_user.id
    ):
        return None

    return ticket


def list_tickets(
    db: Session,
    current_user: User,
    *,
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
    assignee_id: int | None = None,
    unassigned: bool | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> dict:
    filters = []

    if current_user.role == UserRole.CUSTOMER:
        filters.append(Ticket.customer_id == current_user.id)
    else:
        if assignee_id is not None:
            filters.append(Ticket.assignee_id == assignee_id)
        if unassigned is True:
            filters.append(Ticket.assignee_id.is_(None))
        elif unassigned is False:
            filters.append(Ticket.assignee_id.is_not(None))

    if status is not None:
        filters.append(Ticket.status == status)
    if priority is not None:
        filters.append(Ticket.priority == priority)
    if search and search.strip():
        term = f"%{search.strip()}%"
        filters.append(
            or_(Ticket.subject.ilike(term), Ticket.description.ilike(term))
        )

    total = db.scalar(
        select(func.count(Ticket.id)).where(*filters)
    ) or 0

    total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 1
    offset = (page - 1) * page_size

    rows = list(
        db.scalars(
            select(Ticket)
            .options(joinedload(Ticket.customer), joinedload(Ticket.assignee))
            .where(*filters)
            .order_by(Ticket.created_at.desc(), Ticket.id.desc())
            .offset(offset)
            .limit(page_size)
        ).unique().all()
    )

    return {
        "items": [serialize_ticket(t) for t in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


def update_ticket(
    db: Session,
    ticket: Ticket,
    actor: User,
    changes: dict,
) -> Ticket:
    if "assignee_id" in changes:
        assignee_id = changes["assignee_id"]

        if assignee_id is not None:
            assignee = db.get(User, assignee_id)

            if (
                not assignee
                or not assignee.is_active
                or assignee.role not in (
                    UserRole.AGENT,
                    UserRole.ADMIN,
                )
            ):
                raise ValueError("Invalid ticket assignee")

        if assignee_id != ticket.assignee_id:
            db.add(
                TicketAssignmentHistory(
                    ticket_id=ticket.id,
                    changed_by=actor.id,
                    old_assignee_id=ticket.assignee_id,
                    new_assignee_id=assignee_id,
                )
            )
            ticket.assignee_id = assignee_id

    if "status" in changes:
        new_status = changes["status"]

        if new_status != ticket.status:
            db.add(
                TicketStatusHistory(
                    ticket_id=ticket.id,
                    changed_by=actor.id,
                    old_status=ticket.status.value,
                    new_status=new_status.value,
                )
            )
            ticket.status = new_status

    if "priority" in changes:
        ticket.priority = changes["priority"]

    ticket.updated_at = datetime.now(timezone.utc)
    db.commit()
    return get_ticket(db, ticket.id, actor)  # type: ignore[return-value]
