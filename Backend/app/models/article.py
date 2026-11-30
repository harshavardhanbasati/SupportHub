
from datetime import datetime, timezone

from sqlalchemy import (
    String, Text, DateTime, ForeignKey, Enum
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.enums import ArticleStatus


class ArticleCategory(Base):
    __tablename__ = "article_categories"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    slug: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False
    )

    articles = relationship(
        "Article", back_populates="category"
    )


class Article(Base):
    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    slug: Mapped[str] = mapped_column(
        String(220), unique=True, index=True, nullable=False
    )

    summary: Mapped[str] = mapped_column(
        String(500), default=""
    )

    content: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    status: Mapped[ArticleStatus] = mapped_column(
        Enum(ArticleStatus, name="article_status"),
        default=ArticleStatus.DRAFT,
        nullable=False,
        index=True,
    )

    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("article_categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    category = relationship(
        "ArticleCategory", back_populates="articles"
    )

    author = relationship("User")
