from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ArticleStatus


class ArticleCategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class ArticleCategoryUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class ArticleCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class ArticleCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    summary: str = Field(default="", max_length=500)
    content: str = Field(min_length=10)
    category_id: int | None = None
    status: ArticleStatus = ArticleStatus.DRAFT


class ArticleUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    summary: str | None = Field(default=None, max_length=500)
    content: str | None = Field(default=None, min_length=10)
    category_id: int | None = None
    status: ArticleStatus | None = None


class ArticleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    summary: str
    content: str
    status: ArticleStatus
    category_id: int | None
    category_name: str | None = None
    category_slug: str | None = None
    author_id: int
    author_name: str | None = None
    created_at: datetime
    updated_at: datetime


class ArticleListResponse(BaseModel):
    items: list[ArticleResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
