from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FAQCategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class FAQCategoryUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class FAQCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class FAQCreate(BaseModel):
    category_id: int
    question: str = Field(min_length=5, max_length=300)
    answer: str = Field(min_length=5)
    display_order: int = 0
    is_published: bool = False


class FAQUpdate(BaseModel):
    category_id: int | None = None
    question: str | None = Field(default=None, min_length=5, max_length=300)
    answer: str | None = Field(default=None, min_length=5)
    display_order: int | None = None
    is_published: bool | None = None


class FAQResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int
    category_name: str | None = None
    category_slug: str | None = None
    question: str
    answer: str
    display_order: int
    is_published: bool
    created_at: datetime
