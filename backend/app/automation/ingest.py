
from datetime import datetime

from sqlalchemy import select

from app.database import SessionLocal
from app.models.content import Article, Category, Source
from app.automation.feeds import fetch_feeds
from app.services.ai.processor import process_article


AI_SUMMARY_CATEGORIES = {
    "AI Industry",
    "Research",
    "Developer Updates"
}

FEED_CATEGORIES = (
    "AI Industry",
    "Latest Releases",
    "Research",
    "Developer Updates",
    "Top Repos"
)

MAX_ARTICLES_PER_FEED = 10


def ingest_articles():
    print("Fetching latest articles...")
    results = fetch_feeds()

    db = SessionLocal()
    inserted = 0
    skipped = 0
    failed = 0
    ai_calls = 0
    articles_to_insert = []
    updated = 0
    desired_urls = {
        feed_category: set()
        for feed_category in FEED_CATEGORIES
    }

    try:
        categories = {
            category.slug: category.id
            for category in db.scalars(select(Category)).all()
        }

        sources = {
            source.name: source.id
            for source in db.scalars(select(Source)).all()
        }

        existing_articles = {
            article.original_url: article
            for article in db.scalars(
                select(Article).where(
                    Article.original_url.is_not(None)
                )
            ).all()
        }

        seen = set()

        for articles in results.values():
            for item in articles:
                try:
                    url = item.get("url")

                    if not url or url in seen:
                        skipped += 1
                        continue

                    seen.add(url)

                    print(f"\nProcessing: {item['title']}")

                    if item.get("category") in AI_SUMMARY_CATEGORIES:
                        description = item.get("summary") or ""

                        if not description.strip():
                            skipped += 1
                            print("Skipped: No article description")
                            continue

                        ai = process_article(
                            title=item["title"],
                            intro=description,
                            source=item["source"]
                        )

                        ai_calls += 1

                        if not ai["is_relevant"]:
                            skipped += 1
                            print("Skipped: Not AI-related")
                            continue

                        summary = ai["summary"]
                        feed_category = ai["feed_category"]
                        topic_category = ai["topic_category"]

                    else:
                        summary = item.get("summary") or ""
                        feed_category = item["category"]
                        topic_category = "artificial-intelligence"

                    category_id = categories.get(topic_category)

                    if not category_id:
                        skipped += 1
                        print("Skipped: Category not found")
                        continue

                    if len(desired_urls[feed_category]) >= MAX_ARTICLES_PER_FEED:
                        skipped += 1
                        continue

                    desired_urls[feed_category].add(url)

                    existing_article = existing_articles.get(url)

                    if existing_article:
                        existing_article.category_id = category_id
                        existing_article.title = item["title"]
                        existing_article.summary = summary
                        existing_article.content = item.get("summary")
                        existing_article.feed_category = feed_category
                        existing_article.published_at = datetime.fromisoformat(
                            item["published"]
                        )
                        existing_article.source_id = sources.get(item["source"])
                        updated += 1
                        skipped += 1
                        print("Updated: Existing article category")
                        continue

                    article = Article(
                        source_id=sources.get(item["source"]),
                        category_id=category_id,
                        title=item["title"],
                        summary=summary,
                        content=item.get("summary"),
                        original_url=url,
                        published_at=datetime.fromisoformat(
                            item["published"]
                        ),
                        feed_category=feed_category
                    )

                    articles_to_insert.append(article)

                except Exception as error:
                    failed += 1
                    print(f"Failed: {item.get('title', 'Unknown')} - {error}")

        removed = 0
        for feed_category in FEED_CATEGORIES:
            stored_articles = db.scalars(
                select(Article).where(
                    Article.feed_category == feed_category
                )
            ).all()

            for stored_article in stored_articles:
                if stored_article.original_url not in desired_urls[feed_category]:
                    db.delete(stored_article)
                    removed += 1

        if articles_to_insert:
            print(f"\nNew articles prepared: {len(articles_to_insert)}")
            db.add_all(articles_to_insert)

        db.commit()
        inserted = len(articles_to_insert)

        if updated:
            print(f"Existing articles updated: {updated}")
        if removed:
            print(f"Old articles removed: {removed}")

        print("\nArticle feed refreshed successfully")

    except Exception as error:
        db.rollback()
        failed += 1
        print(f"\nIngestion failed: {error}")
        print("Previous article feed has been preserved.")

    finally:
        print(f"\nIngestion complete")
        print(f"Saved: {inserted}")
        print(f"Skipped: {skipped}")
        print(f"Failed: {failed}")
        print(f"AI requests: {ai_calls}")
        db.close()


if __name__ == "__main__":
    ingest_articles()
