from slugify import slugify
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.faq import FAQ, FAQCategory


def serialize_faq(faq: FAQ) -> dict:
    return {
        "id": faq.id,
        "category_id": faq.category_id,
        "category_name": faq.category.name if faq.category else None,
        "category_slug": faq.category.slug if faq.category else None,
        "question": faq.question,
        "answer": faq.answer,
        "display_order": faq.display_order,
        "is_published": faq.is_published,
        "created_at": faq.created_at,
    }


def _unique_faq_category_slug(db: Session, name: str, exclude_id: int | None = None) -> str:
    base = slugify(name) or "faq-category"
    candidate = base
    suffix = 2
    while True:
        query = select(FAQCategory.id).where(FAQCategory.slug == candidate)
        if exclude_id is not None:
            query = query.where(FAQCategory.id != exclude_id)
        if not db.scalar(query):
            return candidate
        candidate = f"{base}-{suffix}"
        suffix += 1


def list_faq_categories(db: Session) -> list[FAQCategory]:
    return list(db.scalars(select(FAQCategory).order_by(FAQCategory.name.asc())).all())


def create_faq_category(db: Session, name: str) -> FAQCategory:
    cleaned = name.strip()
    existing = db.scalar(
        select(FAQCategory).where(func.lower(FAQCategory.name) == cleaned.lower())
    )
    if existing:
        raise ValueError("An FAQ category with this name already exists")
    cat = FAQCategory(name=cleaned, slug=_unique_faq_category_slug(db, cleaned))
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def update_faq_category(db: Session, category_id: int, name: str) -> FAQCategory | None:
    cat = db.get(FAQCategory, category_id)
    if not cat:
        return None
    cleaned = name.strip()
    existing = db.scalar(
        select(FAQCategory).where(
            func.lower(FAQCategory.name) == cleaned.lower(),
            FAQCategory.id != category_id,
        )
    )
    if existing:
        raise ValueError("An FAQ category with this name already exists")
    cat.name = cleaned
    cat.slug = _unique_faq_category_slug(db, cleaned, exclude_id=category_id)
    db.commit()
    db.refresh(cat)
    return cat


def delete_faq_category(db: Session, category_id: int) -> bool:
    cat = db.get(FAQCategory, category_id)
    if not cat:
        return False
    db.delete(cat)
    db.commit()
    return True


def list_faqs(
    db: Session,
    *,
    published_only: bool,
    category_id: int | None = None,
    category_slug: str | None = None,
    search: str | None = None,
) -> list[dict]:
    filters = []
    if published_only:
        filters.append(FAQ.is_published.is_(True))
    if category_id is not None:
        filters.append(FAQ.category_id == category_id)
    if category_slug:
        cat = db.scalar(select(FAQCategory).where(FAQCategory.slug == category_slug))
        if not cat:
            return []
        filters.append(FAQ.category_id == cat.id)
    if search and search.strip():
        term = f"%{search.strip()}%"
        filters.append(or_(FAQ.question.ilike(term), FAQ.answer.ilike(term)))

    rows = list(
        db.scalars(
            select(FAQ)
            .options(joinedload(FAQ.category))
            .where(*filters)
            .order_by(FAQ.display_order.asc(), FAQ.id.asc())
        ).all()
    )
    return [serialize_faq(f) for f in rows]


def create_faq(
    db: Session,
    *,
    category_id: int,
    question: str,
    answer: str,
    display_order: int,
    is_published: bool,
) -> dict:
    if not db.get(FAQCategory, category_id):
        raise ValueError("Selected FAQ category does not exist")
    faq = FAQ(
        category_id=category_id,
        question=question.strip(),
        answer=answer.strip(),
        display_order=display_order,
        is_published=is_published,
    )
    db.add(faq)
    db.commit()
    saved = db.scalar(
        select(FAQ).options(joinedload(FAQ.category)).where(FAQ.id == faq.id)
    )
    return serialize_faq(saved)  # type: ignore[arg-type]


def update_faq(db: Session, faq_id: int, changes: dict) -> dict | None:
    faq = db.get(FAQ, faq_id)
    if not faq:
        return None
    if "category_id" in changes and changes["category_id"] is not None:
        if not db.get(FAQCategory, changes["category_id"]):
            raise ValueError("Selected FAQ category does not exist")
        faq.category_id = changes["category_id"]
    if "question" in changes and changes["question"] is not None:
        faq.question = changes["question"].strip()
    if "answer" in changes and changes["answer"] is not None:
        faq.answer = changes["answer"].strip()
    if "display_order" in changes and changes["display_order"] is not None:
        faq.display_order = changes["display_order"]
    if "is_published" in changes and changes["is_published"] is not None:
        faq.is_published = changes["is_published"]

    db.commit()
    saved = db.scalar(
        select(FAQ).options(joinedload(FAQ.category)).where(FAQ.id == faq.id)
    )
    return serialize_faq(saved)  # type: ignore[arg-type]


def delete_faq(db: Session, faq_id: int) -> bool:
    faq = db.get(FAQ, faq_id)
    if not faq:
        return False
    db.delete(faq)
    db.commit()
    return True
