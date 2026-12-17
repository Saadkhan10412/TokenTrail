
from uuid import UUID
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models.content import Article
from app.models.activity import ArticleView
from app.models.users import ArticleBookmark, Profile
from app.utils.dependencies import get_current_user
from app.services.profile import create_profile
from app.schemas.article import ArticleResponse, ArticleListResponse


router = APIRouter(
    prefix="/articles",
    tags=["Articles"]
)


@router.get("/", response_model=ArticleListResponse)
def get_articles(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    category: str | None = None,
    feed_category: str | None = None,
    source_id: UUID | None = None,
    db: Session = Depends(get_db)
):
    query = select(Article).options(
        selectinload(Article.source),
        selectinload(Article.category)
    )

    total_query = select(func.count()).select_from(Article)

    if category:
        query = query.join(Article.category).where(
            Article.category.has(slug=category)
        )
        total_query = total_query.join(Article.category).where(
            Article.category.has(slug=category)
        )

    if feed_category:
        query = query.where(Article.feed_category == feed_category)
        total_query = total_query.where(
            Article.feed_category == feed_category
        )

    if source_id:
        query = query.where(Article.source_id == source_id)
        total_query = total_query.where(
            Article.source_id == source_id
        )

    total = db.scalar(total_query)

    articles = db.scalars(
        query
        .order_by(
            Article.published_at.desc().nulls_last(),
            Article.created_at.desc()
        )
        .offset((page - 1) * limit)
        .limit(limit)
    ).all()

    return {
        "items": articles,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": ceil(total / limit) if total else 0
    }


@router.get("/bookmarks")
def get_saved_articles(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    results = db.execute(
        select(ArticleBookmark, Article)
        .join(Article, ArticleBookmark.article_id == Article.id)
        .options(selectinload(Article.category))
        .where(ArticleBookmark.user_id == user["id"])
        .order_by(ArticleBookmark.created_at.desc())
    ).all()
    return [
        {
            "id": article.id,
            "title": article.title,
            "category": article.category.name if article.category else None,
            "url": article.original_url,
            "saved_at": bookmark.created_at,
        }
        for bookmark, article in results
    ]


@router.get("/{article_id}", response_model=ArticleResponse)
def get_article(
    article_id: UUID,
    db: Session = Depends(get_db)
):
    article = db.scalar(
        select(Article)
        .options(
            selectinload(Article.source),
            selectinload(Article.category)
        )
        .where(Article.id == article_id)
    )

    if not article:
        raise HTTPException(
            status_code=404,
            detail="Article not found"
        )

    return article


@router.post("/{article_id}/view", status_code=status.HTTP_201_CREATED)
def record_article_view(
    article_id: UUID,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db.get(Profile, user["id"]):
        if not user.get("username"):
            raise HTTPException(409, "A username is required before recording activity.")
        create_profile(db, user["id"], user["username"])

    article = db.scalar(
        select(Article)
        .options(selectinload(Article.category))
        .where(Article.id == article_id)
    )
    if not article:
        raise HTTPException(404, "Article not found")

    db.add(ArticleView(
        user_id=user["id"],
        article_id=article.id,
        content_ref=article.id,
        content_title=article.title,
        content_category=article.category.name if article.category else None,
        content_url=article.original_url,
    ))
    db.commit()
    return {"message": "Article view recorded"}
