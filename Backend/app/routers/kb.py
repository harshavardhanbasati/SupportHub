from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.permissions import require_admin
from app.db.database import get_db
from app.models.enums import ArticleStatus
from app.models.user import User
from app.schemas.kb import (
    ArticleCategoryCreate,
    ArticleCategoryResponse,
    ArticleCategoryUpdate,
    ArticleCreate,
    ArticleListResponse,
    ArticleResponse,
    ArticleUpdate,
)
from app.services import kb_service


router = APIRouter(prefix="/kb", tags=["Knowledge Base"])


@router.get("/categories", response_model=list[ArticleCategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return kb_service.list_categories(db)


@router.post(
    "/categories",
    response_model=ArticleCategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_category(
    payload: ArticleCategoryCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    try:
        return kb_service.create_category(db, payload.name)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.patch("/categories/{category_id}", response_model=ArticleCategoryResponse)
def edit_category(
    category_id: int,
    payload: ArticleCategoryUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    try:
        cat = kb_service.update_category(db, category_id, payload.name)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return cat


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_category(
    category_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    if not kb_service.delete_category(db, category_id):
        raise HTTPException(status_code=404, detail="Category not found")


@router.get("/articles", response_model=ArticleListResponse)
def get_public_articles(
    category_id: int | None = None,
    category_slug: str | None = None,
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return kb_service.list_articles(
        db,
        published_only=True,
        category_id=category_id,
        category_slug=category_slug,
        search=search,
        page=page,
        page_size=page_size,
    )


@router.get("/articles/{slug}", response_model=ArticleResponse)
def get_public_article(slug: str, db: Session = Depends(get_db)):
    article = kb_service.get_published_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.get("/manage/articles", response_model=ArticleListResponse)
def list_manage_articles(
    article_status: ArticleStatus | None = Query(default=None, alias="status"),
    category_id: int | None = None,
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    return kb_service.list_articles(
        db,
        published_only=False,
        status=article_status,
        category_id=category_id,
        search=search,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/manage/articles",
    response_model=ArticleResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_manage_article(
    payload: ArticleCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    try:
        return kb_service.create_article(
            db,
            author=admin,
            title=payload.title,
            summary=payload.summary,
            content=payload.content,
            category_id=payload.category_id,
            status=payload.status,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.get("/manage/articles/{article_id}", response_model=ArticleResponse)
def get_manage_article(
    article_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    article = kb_service.get_article_by_id(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.patch("/manage/articles/{article_id}", response_model=ArticleResponse)
def update_manage_article(
    article_id: int,
    payload: ArticleUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No changes supplied")
    try:
        updated = kb_service.update_article(db, article_id=article_id, changes=changes)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    if not updated:
        raise HTTPException(status_code=404, detail="Article not found")
    return updated


@router.delete("/manage/articles/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_manage_article(
    article_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    if not kb_service.delete_article(db, article_id):
        raise HTTPException(status_code=404, detail="Article not found")
