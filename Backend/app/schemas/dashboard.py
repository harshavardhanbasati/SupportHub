from pydantic import BaseModel

from app.schemas.ticket import TicketResponse
from app.schemas.user import AuditLogResponse


class DashboardSummaryResponse(BaseModel):
    role: str
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    waiting_tickets: int
    resolved_tickets: int
    closed_tickets: int
    unassigned_tickets: int | None = None
    assigned_to_me: int | None = None
    urgent_tickets: int | None = None
    total_users: int | None = None
    active_users: int | None = None
    total_agents: int | None = None
    published_articles: int | None = None
    draft_articles: int | None = None
    published_faqs: int | None = None
    recent_tickets: list[TicketResponse] = []
    recent_audit_logs: list[AuditLogResponse] = []
