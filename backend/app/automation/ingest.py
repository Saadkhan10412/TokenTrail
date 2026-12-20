
from datetime import datetime

from sqlalchemy import select

from app.database import SessionLocal
from app.models.content import Article, Category, Source
from app.automation.feeds import fetch_feeds
from app.services.ai.processor import process_article


AI_SUMMARY_CATEGORIES = {
    "AI Industry",
    "Developer Updates"
}


def ingest_articles():
    print("Fetching latest articles...")
    results = fetch_feeds()

    db = SessionLocal()
    inserted = 0
    skipped = 0
    failed = 0
    ai_calls = 0
    articles_to_insert = []

    try:
        categories = {
            category.slug: category.id
            for category in db.scalars(select(Category)).all()
        }

        sources = {
            source.name: source.id
            for source in db.scalars(select(Source)).all()
        }

        existing_urls = set(
            db.scalars(
                select(Article.original_url).where(
                    Article.original_url.is_not(None)
                )
            ).all()
        )

        seen = set()

        for articles in results.values():
            for item in articles:
                try:
                    url = item.get("url")

                    if not url or url in seen:
                        skipped += 1
                        continue

                    seen.add(url)

                    if url in existing_urls:
                        skipped += 1
                        print("Skipped: Article already exists")
                        continue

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

        if not articles_to_insert:
            print("\nNo valid articles found.")
            print("Existing articles have been preserved.")
            return

        print(f"\nNew articles prepared: {len(articles_to_insert)}")
        db.add_all(articles_to_insert)
        db.commit()

        inserted = len(articles_to_insert)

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
