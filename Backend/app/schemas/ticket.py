from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import TicketStatus, TicketPriority


class TicketCreate(BaseModel):
    subject: str = Field(min_length=5, max_length=200)
    description: str = Field(min_length=10, max_length=10000)
    priority: TicketPriority = TicketPriority.NORMAL


class TicketUpdate(BaseModel):
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assignee_id: int | None = None


class TicketStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    changed_by: int
    actor_name: str | None = None
    old_status: str
    new_status: str
    created_at: datetime


class TicketAssignmentHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    changed_by: int
    actor_name: str | None = None
    old_assignee_id: int | None
    old_assignee_name: str | None = None
    new_assignee_id: int | None
    new_assignee_name: str | None = None
    created_at: datetime


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    customer_id: int
    customer_name: str | None = None
    customer_email: str | None = None
    assignee_id: int | None
    assignee_name: str | None = None
    created_at: datetime
    updated_at: datetime


class TicketDetailResponse(TicketResponse):
    status_history: list[TicketStatusHistoryResponse] = []
    assignment_history: list[TicketAssignmentHistoryResponse] = []


class TicketListResponse(BaseModel):
    items: list[TicketResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
