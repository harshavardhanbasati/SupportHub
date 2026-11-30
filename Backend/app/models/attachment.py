
from datetime import datetime, timezone

from sqlalchemy import (
    String, Integer, DateTime, ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Attachment(Base):
    __tablename__ = "attachments"

    id: Mapped[int] = mapped_column(primary_key=True)

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    uploader_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False
    )

    original_name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    storage_path: Mapped[str] = mapped_column(
        String(500), nullable=False
    )

    content_type: Mapped[str] = mapped_column(
        String(120), nullable=False
    )

    size: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    ticket = relationship(
        "Ticket", back_populates="attachments"
    )

    uploader = relationship("User")
