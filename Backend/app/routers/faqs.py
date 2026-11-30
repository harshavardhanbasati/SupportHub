from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.permissions import require_admin
from app.db.database import get_db
from app.models.user import User
from app.schemas.faq import (
    FAQCategoryCreate,
    FAQCategoryResponse,
    FAQCategoryUpdate,
    FAQCreate,
    FAQResponse,
    FAQUpdate,
)
from app.services import faq_service


router = APIRouter(prefix="/faqs", tags=["FAQs"])


@router.get("/categories", response_model=list[FAQCategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return faq_service.list_faq_categories(db)


@router.post(
    "/categories",
    response_model=FAQCategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_category(
    payload: FAQCategoryCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    try:
        return faq_service.create_faq_category(db, payload.name)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.patch("/categories/{category_id}", response_model=FAQCategoryResponse)
def edit_category(
    category_id: int,
    payload: FAQCategoryUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    try:
        cat = faq_service.update_faq_category(db, category_id, payload.name)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    if not cat:
        raise HTTPException(status_code=404, detail="FAQ category not found")
    return cat


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_category(
    category_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    if not faq_service.delete_faq_category(db, category_id):
        raise HTTPException(status_code=404, detail="FAQ category not found")


@router.get("/", response_model=list[FAQResponse])
def get_public_faqs(
    category_id: int | None = None,
    category_slug: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    return faq_service.list_faqs(
        db,
        published_only=True,
        category_id=category_id,
        category_slug=category_slug,
        search=search,
    )


@router.get("/manage", response_model=list[FAQResponse])
def list_manage_faqs(
    category_id: int | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    return faq_service.list_faqs(
        db,
        published_only=False,
        category_id=category_id,
        search=search,
    )


@router.post(
    "/manage",
    response_model=FAQResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_manage_faq(
    payload: FAQCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    try:
        return faq_service.create_faq(
            db,
            category_id=payload.category_id,
            question=payload.question,
            answer=payload.answer,
            display_order=payload.display_order,
            is_published=payload.is_published,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.patch("/manage/{faq_id}", response_model=FAQResponse)
def update_manage_faq(
    faq_id: int,
    payload: FAQUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No changes supplied")
    try:
        updated = faq_service.update_faq(db, faq_id, changes)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    if not updated:
        raise HTTPException(status_code=404, detail="FAQ not found")
    return updated


@router.delete("/manage/{faq_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_manage_faq(
    faq_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    if not faq_service.delete_faq(db, faq_id):
        raise HTTPException(status_code=404, detail="FAQ not found")
