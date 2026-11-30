from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.article import Article
from app.models.audit_log import AuditLog
from app.models.enums import ArticleStatus, TicketPriority, TicketStatus, UserRole
from app.models.faq import FAQ
from app.models.ticket import Ticket
from app.models.user import User
from app.services.ticket_service import serialize_ticket


def get_dashboard_summary(db: Session, current_user: User) -> dict:
    base_filter = []
    if current_user.role == UserRole.CUSTOMER:
        base_filter.append(Ticket.customer_id == current_user.id)

    def count_status(status_val: TicketStatus | None = None) -> int:
        q = select(func.count(Ticket.id)).where(*base_filter)
        if status_val is not None:
            q = q.where(Ticket.status == status_val)
        return db.scalar(q) or 0

    recent_rows = list(
        db.scalars(
            select(Ticket)
            .options(joinedload(Ticket.customer), joinedload(Ticket.assignee))
            .where(*base_filter)
            .order_by(Ticket.updated_at.desc(), Ticket.id.desc())
            .limit(6)
        ).unique().all()
    )

    summary: dict = {
        "role": current_user.role.value,
        "total_tickets": count_status(),
        "open_tickets": count_status(TicketStatus.OPEN),
        "in_progress_tickets": count_status(TicketStatus.IN_PROGRESS),
        "waiting_tickets": count_status(TicketStatus.WAITING),
        "resolved_tickets": count_status(TicketStatus.RESOLVED),
        "closed_tickets": count_status(TicketStatus.CLOSED),
        "recent_tickets": [serialize_ticket(t) for t in recent_rows],
        "recent_audit_logs": [],
    }

    if current_user.role in (UserRole.AGENT, UserRole.ADMIN):
        summary["unassigned_tickets"] = (
            db.scalar(select(func.count(Ticket.id)).where(Ticket.assignee_id.is_(None)))
            or 0
        )
        summary["assigned_to_me"] = (
            db.scalar(
                select(func.count(Ticket.id)).where(
                    Ticket.assignee_id == current_user.id,
                    Ticket.status.in_(
                        [TicketStatus.OPEN, TicketStatus.IN_PROGRESS, TicketStatus.WAITING]
                    ),
                )
            )
            or 0
        )
        summary["urgent_tickets"] = (
            db.scalar(
                select(func.count(Ticket.id)).where(
                    Ticket.priority == TicketPriority.URGENT,
                    Ticket.status.in_(
                        [TicketStatus.OPEN, TicketStatus.IN_PROGRESS, TicketStatus.WAITING]
                    ),
                )
            )
            or 0
        )

    if current_user.role == UserRole.ADMIN:
        summary["total_users"] = db.scalar(select(func.count(User.id))) or 0
        summary["active_users"] = (
            db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0
        )
        summary["total_agents"] = (
            db.scalar(
                select(func.count(User.id)).where(
                    User.is_active.is_(True),
                    User.role.in_([UserRole.AGENT, UserRole.ADMIN]),
                )
            )
            or 0
        )
        summary["published_articles"] = (
            db.scalar(
                select(func.count(Article.id)).where(
                    Article.status == ArticleStatus.PUBLISHED
                )
            )
            or 0
        )
        summary["draft_articles"] = (
            db.scalar(
                select(func.count(Article.id)).where(
                    Article.status == ArticleStatus.DRAFT
                )
            )
            or 0
        )
        summary["published_faqs"] = (
            db.scalar(select(func.count(FAQ.id)).where(FAQ.is_published.is_(True))) or 0
        )
        summary["recent_audit_logs"] = list(
            db.scalars(
                select(AuditLog).order_by(AuditLog.created_at.desc()).limit(6)
            ).all()
        )

    return summary
