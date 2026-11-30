
from datetime import datetime, timezone

from sqlalchemy import (
    Text, DateTime, ForeignKey, Boolean
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class TicketMessage(Base):
    __tablename__ = "ticket_messages"

    id: Mapped[int] = mapped_column(primary_key=True)

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False
    )

    body: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    is_internal: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    ticket = relationship(
        "Ticket", back_populates="messages"
    )

    author = relationship(
        "User", back_populates="messages"
    )
