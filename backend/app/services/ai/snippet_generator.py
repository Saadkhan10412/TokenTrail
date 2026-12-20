
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.content import Article, Category, Snippet
from app.services.ai.client import generate_json


CATEGORIES = [
    "ai-research",
    "artificial-intelligence",
    "computer-vision",
    "developer-tools",
    "large-language-models",
    "machine-learning",
    "robotics"
]


def normalize_title(title):
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def get_categories(db):
    return {
        category.slug: category.id
        for category in db.scalars(
            select(Category).where(Category.slug.in_(CATEGORIES))
        ).all()
    }


def create_snippet(db, result, category_ids, article_id=None):
    title = result.get("title")
    content = result.get("content")
    takeaway = result.get("takeaway")
    category = result.get("category")
    difficulty = result.get("difficulty")
    read_time = result.get("estimated_read_time")

    if not all(
        isinstance(value, str) and value.strip()
        for value in [title, content, takeaway]
    ):
        return None

    if not title.strip().endswith("?"):
        return None

    if category not in category_ids:
        return None

    if difficulty not in ["Beginner", "Intermediate", "Advanced"]:
        return None

    if not isinstance(read_time, int) or read_time < 1:
        return None

    existing_titles = db.scalars(
        select(Snippet.title)
    ).all()

    normalized = normalize_title(title)

    if any(normalize_title(item) == normalized for item in existing_titles):
        print(f"Duplicate snippet skipped: {title}")
        return None

    snippet = Snippet(
        article_id=article_id,
        category_id=category_ids[category],
        title=title.strip(),
        content=content.strip(),
        takeaway=takeaway.strip(),
        difficulty=difficulty,
        estimated_read_time=read_time,
        is_published=True
    )

    db.add(snippet)
    db.flush()

    print(f"Snippet prepared: {snippet.title}")
    return snippet


def generate_article_snippet(db: Session, article: Article):
    existing = db.scalar(
        select(Snippet.id).where(
            Snippet.article_id == article.id
        )
    )

    if existing:
        print(f"Snippet already exists: {article.title}")
        return None

    category_ids = get_categories(db)

    if len(category_ids) != len(CATEGORIES):
        print("Some snippet categories are missing.")
        return None

    prompt = f"""
Create one educational TokenTrail snippet from this AI article.

Article title: {article.title}
Article summary: {article.summary or ""}
Article content: {(article.content or "")[:3000]}

Return exactly one valid JSON object and no other text:
{{
    "title": "A catchy question?",
    "content": "A complete and understandable explanation.",
    "takeaway": "The most important learning point.",
    "category": "machine-learning",
    "difficulty": "Beginner",
    "estimated_read_time": 2
}}

Rules:
- The title MUST be a catchy question ending with ?.
- Explain the underlying concept or development.
- Do not merely rewrite the article headline.
- Make the explanation educational and self-contained.
- Do not invent facts beyond the supplied article.
- Avoid unnecessary technical jargon.
- Use 100-160 words for the explanation.
- Choose one category from: {", ".join(CATEGORIES)}.
- Difficulty must be Beginner, Intermediate, or Advanced.
- Reading time must be an integer in minutes.
"""

    result = generate_json(prompt)

    return create_snippet(
        db,
        result,
        category_ids,
        article_id=article.id
    )


def generate_evergreen_snippet(db: Session):
    category_ids = get_categories(db)

    if len(category_ids) != len(CATEGORIES):
        print("Some snippet categories are missing.")
        return None

    existing_titles = db.scalars(
        select(Snippet.title).where(
            Snippet.article_id.is_(None)
        )
    ).all()

    rejected_titles = []

    for attempt in range(3):
        prompt = f"""
Create one original evergreen AI learning snippet for TokenTrail.

Existing questions:
{existing_titles + rejected_titles}

Do not use or closely paraphrase any existing question.
Generate a genuinely different AI concept on this attempt.

Return exactly one valid JSON object and no other text:
{{
    "title": "A catchy question?",
    "content": "A complete and understandable explanation.",
    "takeaway": "The most important learning point.",
    "category": "machine-learning",
    "difficulty": "Beginner",
    "estimated_read_time": 2
}}

Rules:
- The title MUST be a catchy question ending with ?.
- Teach a fundamental AI concept that remains useful over time.
- Choose a concept not already covered by the existing questions.
- Make the explanation educational and self-contained.
- Use 100-160 words for the explanation.
- Avoid repetitive or generic questions.
- Choose one category from: {", ".join(CATEGORIES)}.
- Difficulty must be Beginner, Intermediate, or Advanced.
- Reading time must be an integer in minutes.
"""

        result = generate_json(prompt, temperature=0.8)
        snippet = create_snippet(db, result, category_ids)

        if snippet:
            return snippet

        title = result.get("title") if isinstance(result, dict) else None
        if isinstance(title, str) and title.strip():
            rejected_titles.append(title.strip())

    return None
