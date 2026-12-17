from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import Date, cast, func, select, union_all
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.activity import ArticleView, SnippetView
from app.schemas.progress import (
    ActivityDay,
    ProgressResponse,
    ProgressStats,
    RecentExploration,
    TopicActivity,
)
from app.utils.dependencies import get_current_user


router = APIRouter(prefix="/progress", tags=["Progress"])


@router.get("/me", response_model=ProgressResponse)
def get_my_progress(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = user["id"]
    today = datetime.now(timezone.utc).date()

    article_dates = select(
        cast(func.timezone("UTC", ArticleView.viewed_at), Date).label("activity_date")
    ).where(ArticleView.user_id == user_id)
    snippet_dates = select(
        cast(func.timezone("UTC", SnippetView.viewed_at), Date).label("activity_date")
    ).where(SnippetView.user_id == user_id)
    date_rows = db.scalars(
        select(union_all(article_dates, snippet_dates).subquery().c.activity_date).distinct()
    ).all()
    active_dates = set(date_rows)

    streak = 0
    cursor = today if today in active_dates else today - timedelta(days=1)
    while cursor in active_dates:
        streak += 1
        cursor -= timedelta(days=1)

    week_start = today - timedelta(days=6)
    article_activity = db.execute(
        select(
            cast(func.timezone("UTC", ArticleView.viewed_at), Date).label("activity_date"),
            func.count(ArticleView.id),
        )
        .where(
            ArticleView.user_id == user_id,
            ArticleView.viewed_at >= datetime.combine(week_start, time.min, timezone.utc),
        )
        .group_by("activity_date")
    ).all()
    snippet_activity = db.execute(
        select(
            cast(func.timezone("UTC", SnippetView.viewed_at), Date).label("activity_date"),
            func.count(SnippetView.id),
        )
        .where(
            SnippetView.user_id == user_id,
            SnippetView.viewed_at >= datetime.combine(week_start, time.min, timezone.utc),
        )
        .group_by("activity_date")
    ).all()
    daily_counts: dict[date, int] = {}
    for activity_date, count in [*article_activity, *snippet_activity]:
        daily_counts[activity_date] = daily_counts.get(activity_date, 0) + count
    activity = [
        ActivityDay(date=week_start + timedelta(days=offset), count=daily_counts.get(week_start + timedelta(days=offset), 0))
        for offset in range(7)
    ]

    article_topics = db.execute(
        select(ArticleView.content_category, func.count(func.distinct(ArticleView.content_ref)))
        .where(ArticleView.user_id == user_id, ArticleView.content_category.is_not(None))
        .group_by(ArticleView.content_category)
    ).all()
    snippet_topics = db.execute(
        select(SnippetView.content_category, func.count(func.distinct(SnippetView.content_ref)))
        .where(SnippetView.user_id == user_id, SnippetView.content_category.is_not(None))
        .group_by(SnippetView.content_category)
    ).all()
    topic_counts: dict[str, int] = {}
    for category, count in [*article_topics, *snippet_topics]:
        topic_counts[category] = topic_counts.get(category, 0) + count
    topics = [
        TopicActivity(name=name, explored_count=count)
        for name, count in sorted(topic_counts.items(), key=lambda item: (-item[1], item[0].casefold()))
    ]

    article_rows = db.scalars(
        select(ArticleView)
        .where(ArticleView.user_id == user_id)
        .order_by(ArticleView.viewed_at.desc())
        .limit(50)
    ).all()
    snippet_rows = db.scalars(
        select(SnippetView)
        .where(SnippetView.user_id == user_id)
        .order_by(SnippetView.viewed_at.desc())
        .limit(50)
    ).all()
    combined_recent = [
        RecentExploration(
            content_type="article",
            content_id=view.content_ref,
            title=view.content_title,
            category=view.content_category,
            explored_at=view.viewed_at,
            url=view.content_url,
        )
        for view in article_rows
    ] + [
        RecentExploration(
            content_type="snippet",
            content_id=view.content_ref,
            title=view.content_title,
            category=view.content_category,
            explored_at=view.viewed_at,
            url=f"snippets.html?id={view.snippet_id}" if view.snippet_id else None,
        )
        for view in snippet_rows
    ]
    combined_recent.sort(key=lambda item: item.explored_at, reverse=True)

    recent: list[RecentExploration] = []
    seen_recent: set[tuple[str, str]] = set()
    for item in combined_recent:
        key = (item.content_type, item.content_id)
        if key in seen_recent:
            continue
        seen_recent.add(key)
        recent.append(item)
        if len(recent) == 10:
            break

    article_count = db.scalar(
        select(func.count(func.distinct(ArticleView.content_ref))).where(ArticleView.user_id == user_id)
    ) or 0
    snippet_count = db.scalar(
        select(func.count(func.distinct(SnippetView.content_ref))).where(SnippetView.user_id == user_id)
    ) or 0

    return ProgressResponse(
        timezone="UTC",
        streak=streak,
        activity=activity,
        topics=topics,
        recently_explored=recent[:10],
        stats=ProgressStats(
            active_days=len(active_dates),
            articles_explored=article_count,
            snippets_explored=snippet_count,
        ),
    )
