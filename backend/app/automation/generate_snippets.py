
from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select, delete, exists, func

from app.database import SessionLocal
from app.models.content import Article, Snippet
from app.models.activity import SnippetGeneration
from app.models.users import SnippetBookmark

from app.services.ai.snippet_generator import (
    generate_article_snippet,
    generate_evergreen_snippet
)


ARTICLE_LIMIT = 6
EVERGREEN_LIMIT = 4
DAILY_LIMIT = 10
STORAGE_LIMIT = 1000


def get_today():
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()


def get_daily_record(db, today):
    record = db.scalar(
        select(SnippetGeneration)
        .where(SnippetGeneration.generation_date == today)
        .with_for_update()
    )

    if not record:
        record = SnippetGeneration(
            generation_date=today,
            article_count=0,
            evergreen_count=0
        )
        db.add(record)
        db.commit()

        record = db.scalar(
            select(SnippetGeneration)
            .where(SnippetGeneration.generation_date == today)
            .with_for_update()
        )

    return record


def make_storage_space(db):
    total = db.scalar(
        select(func.count(Snippet.id))
    ) or 0

    required = max(0, total - STORAGE_LIMIT + 1)

    if required == 0:
        return True

    bookmarked = exists(
        select(SnippetBookmark.id).where(
            SnippetBookmark.snippet_id == Snippet.id
        )
    )

    removable_ids = db.scalars(
        select(Snippet.id)
        .where(~bookmarked)
        .order_by(Snippet.created_at.asc())
        .limit(required)
    ).all()

    if len(removable_ids) < required:
        print("Storage full: no unbookmarked snippets available.")
        return False

    db.execute(
        delete(Snippet).where(
            Snippet.id.in_(removable_ids)
        )
    )

    db.flush()

    print(f"Removed {len(removable_ids)} old unbookmarked snippets.")
    return True


def run_snippet_generation():
    db = SessionLocal()

    created = 0
    skipped = 0
    failed = 0

    today = get_today()

    try:
        record = get_daily_record(db, today)

        remaining_articles = max(
            0, ARTICLE_LIMIT - record.article_count
        )

        remaining_evergreen = max(
            0, EVERGREEN_LIMIT - record.evergreen_count
        )

        print(f"\nGeneration date: {today}")
        print(f"Article snippets remaining: {remaining_articles}")
        print(f"Evergreen snippets remaining: {remaining_evergreen}")

        articles = db.scalars(
            select(Article)
            .where(
                Article.summary.is_not(None),
                Article.summary != "",
                ~Article.snippets.any()
            )
            .order_by(Article.published_at.desc().nullslast())
            .limit(remaining_articles)
        ).all()

        print(f"\nArticles selected: {len(articles)}")

        for article in articles:
            try:
                record = get_daily_record(db, today)

                if record.article_count >= ARTICLE_LIMIT:
                    break

                if record.article_count + record.evergreen_count >= DAILY_LIMIT:
                    break

                if not make_storage_space(db):
                    db.rollback()
                    break

                snippet = generate_article_snippet(db, article)

                if snippet:
                    record.article_count += 1
                    db.commit()
                    created += 1
                else:
                    db.rollback()
                    skipped += 1

            except Exception as error:
                db.rollback()
                failed += 1
                print(f"Article failed: {article.title} - {error}")

        record = get_daily_record(db, today)

        remaining_evergreen = min(
            EVERGREEN_LIMIT - record.evergreen_count,
            DAILY_LIMIT - record.article_count - record.evergreen_count
        )

        for _ in range(max(0, remaining_evergreen)):
            try:
                record = get_daily_record(db, today)

                if record.evergreen_count >= EVERGREEN_LIMIT:
                    break

                if record.article_count + record.evergreen_count >= DAILY_LIMIT:
                    break

                if not make_storage_space(db):
                    db.rollback()
                    break

                snippet = generate_evergreen_snippet(db)

                if snippet:
                    record.evergreen_count += 1
                    db.commit()
                    created += 1
                else:
                    db.rollback()
                    skipped += 1

            except Exception as error:
                db.rollback()
                failed += 1
                print(f"Evergreen generation failed: {error}")

        total = db.scalar(
            select(func.count(Snippet.id))
        ) or 0

        record = db.scalar(
            select(SnippetGeneration)
            .where(SnippetGeneration.generation_date == today)
        )

        print("\nSnippet generation complete")
        print(f"Article snippets today: {record.article_count}")
        print(f"Evergreen snippets today: {record.evergreen_count}")
        print(f"Total generated today: {record.article_count + record.evergreen_count}")
        print(f"Created this run: {created}")
        print(f"Skipped: {skipped}")
        print(f"Failed: {failed}")
        print(f"Stored snippets: {total}/{STORAGE_LIMIT}")

    finally:
        db.close()


if __name__ == "__main__":
    run_snippet_generation()
