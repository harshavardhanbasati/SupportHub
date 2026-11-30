
from datetime import datetime, timezone

from sqlalchemy import (
    String, Text, Boolean, Integer,
    DateTime, ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class FAQCategory(Base):
    __tablename__ = "faq_categories"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    slug: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False
    )

    faqs = relationship(
        "FAQ", back_populates="category",
        cascade="all, delete-orphan"
    )


class FAQ(Base):
    __tablename__ = "faqs"

    id: Mapped[int] = mapped_column(primary_key=True)

    category_id: Mapped[int] = mapped_column(
        ForeignKey("faq_categories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    question: Mapped[str] = mapped_column(
        String(300), nullable=False
    )

    answer: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    display_order: Mapped[int] = mapped_column(
        Integer, default=0
    )

    is_published: Mapped[bool] = mapped_column(
        Boolean, default=False, index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    category = relationship(
        "FAQCategory", back_populates="faqs"
    )
