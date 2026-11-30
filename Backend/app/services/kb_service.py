from datetime import datetime, timezone
import math

from slugify import slugify
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.article import Article, ArticleCategory
from app.models.enums import ArticleStatus
from app.models.user import User


def serialize_article(article: Article) -> dict:
    return {
        "id": article.id,
        "title": article.title,
        "slug": article.slug,
        "summary": article.summary,
        "content": article.content,
        "status": article.status,
        "category_id": article.category_id,
        "category_name": article.category.name if article.category else None,
        "category_slug": article.category.slug if article.category else None,
        "author_id": article.author_id,
        "author_name": article.author.name if article.author else None,
        "created_at": article.created_at,
        "updated_at": article.updated_at,
    }


def _unique_category_slug(db: Session, name: str, exclude_id: int | None = None) -> str:
    base = slugify(name) or "category"
    candidate = base
    suffix = 2
    while True:
        query = select(ArticleCategory.id).where(ArticleCategory.slug == candidate)
        if exclude_id is not None:
            query = query.where(ArticleCategory.id != exclude_id)
        if not db.scalar(query):
            return candidate
        candidate = f"{base}-{suffix}"
        suffix += 1


def _unique_article_slug(db: Session, title: str, exclude_id: int | None = None) -> str:
    base = slugify(title)[:200] or "article"
    candidate = base
    suffix = 2
    while True:
        query = select(Article.id).where(Article.slug == candidate)
        if exclude_id is not None:
            query = query.where(Article.id != exclude_id)
        if not db.scalar(query):
            return candidate
        candidate = f"{base[:190]}-{suffix}"
        suffix += 1


def list_categories(db: Session) -> list[ArticleCategory]:
    return list(db.scalars(select(ArticleCategory).order_by(ArticleCategory.name.asc())).all())


def create_category(db: Session, name: str) -> ArticleCategory:
    cleaned = name.strip()
    existing = db.scalar(
        select(ArticleCategory).where(func.lower(ArticleCategory.name) == cleaned.lower())
    )
    if existing:
        raise ValueError("A category with this name already exists")

    cat = ArticleCategory(name=cleaned, slug=_unique_category_slug(db, cleaned))
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def update_category(db: Session, category_id: int, name: str) -> ArticleCategory | None:
    cat = db.get(ArticleCategory, category_id)
    if not cat:
        return None
    cleaned = name.strip()
    existing = db.scalar(
        select(ArticleCategory).where(
            func.lower(ArticleCategory.name) == cleaned.lower(),
            ArticleCategory.id != category_id,
        )
    )
    if existing:
        raise ValueError("A category with this name already exists")
    cat.name = cleaned
    cat.slug = _unique_category_slug(db, cleaned, exclude_id=category_id)
    db.commit()
    db.refresh(cat)
    return cat


def delete_category(db: Session, category_id: int) -> bool:
    cat = db.get(ArticleCategory, category_id)
    if not cat:
        return False
    db.delete(cat)
    db.commit()
    return True


def list_articles(
    db: Session,
    *,
    published_only: bool,
    status: ArticleStatus | None = None,
    category_id: int | None = None,
    category_slug: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> dict:
    filters = []
    if published_only:
        filters.append(Article.status == ArticleStatus.PUBLISHED)
    elif status is not None:
        filters.append(Article.status == status)

    if category_id is not None:
        filters.append(Article.category_id == category_id)
    if category_slug:
        cat = db.scalar(select(ArticleCategory).where(ArticleCategory.slug == category_slug))
        if not cat:
            return {"items": [], "total": 0, "page": page, "page_size": page_size, "total_pages": 1}
        filters.append(Article.category_id == cat.id)

    if search and search.strip():
        term = f"%{search.strip()}%"
        filters.append(
            or_(
                Article.title.ilike(term),
                Article.summary.ilike(term),
                Article.content.ilike(term),
            )
        )

    total = db.scalar(select(func.count(Article.id)).where(*filters)) or 0
    total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 1
    offset = (page - 1) * page_size

    rows = list(
        db.scalars(
            select(Article)
            .options(joinedload(Article.category), joinedload(Article.author))
            .where(*filters)
            .order_by(Article.updated_at.desc(), Article.id.desc())
            .offset(offset)
            .limit(page_size)
        ).unique().all()
    )

    return {
        "items": [serialize_article(a) for a in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


def get_published_article_by_slug(db: Session, slug: str) -> dict | None:
    article = db.scalar(
        select(Article)
        .options(joinedload(Article.category), joinedload(Article.author))
        .where(Article.slug == slug, Article.status == ArticleStatus.PUBLISHED)
    )
    return serialize_article(article) if article else None


def get_article_by_id(db: Session, article_id: int) -> dict | None:
    article = db.scalar(
        select(Article)
        .options(joinedload(Article.category), joinedload(Article.author))
        .where(Article.id == article_id)
    )
    return serialize_article(article) if article else None


def create_article(
    db: Session,
    *,
    author: User,
    title: str,
    summary: str,
    content: str,
    category_id: int | None,
    status: ArticleStatus,
) -> dict:
    if category_id is not None and not db.get(ArticleCategory, category_id):
        raise ValueError("Selected category does not exist")

    cleaned_title = title.strip()
    article = Article(
        title=cleaned_title,
        slug=_unique_article_slug(db, cleaned_title),
        summary=summary.strip(),
        content=content.strip(),
        category_id=category_id,
        status=status,
        author_id=author.id,
    )
    db.add(article)
    db.commit()
    return get_article_by_id(db, article.id)  # type: ignore[return-value]


def update_article(
    db: Session,
    *,
    article_id: int,
    changes: dict,
) -> dict | None:
    article = db.get(Article, article_id)
    if not article:
        return None

    if "category_id" in changes and changes["category_id"] is not None:
        if not db.get(ArticleCategory, changes["category_id"]):
            raise ValueError("Selected category does not exist")

    if "title" in changes and changes["title"] is not None:
        cleaned_title = changes["title"].strip()
        if cleaned_title != article.title:
            article.title = cleaned_title
            article.slug = _unique_article_slug(db, cleaned_title, exclude_id=article.id)

    if "summary" in changes and changes["summary"] is not None:
        article.summary = changes["summary"].strip()
    if "content" in changes and changes["content"] is not None:
        article.content = changes["content"].strip()
    if "category_id" in changes:
        article.category_id = changes["category_id"]
    if "status" in changes and changes["status"] is not None:
        article.status = changes["status"]

    article.updated_at = datetime.now(timezone.utc)
    db.commit()
    return get_article_by_id(db, article.id)


def delete_article(db: Session, article_id: int) -> bool:
    article = db.get(Article, article_id)
    if not article:
        return False
    db.delete(article)
    db.commit()
    return True
