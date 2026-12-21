from app.services.ai.client import generate_json

TOPIC_CATEGORIES = [
    "artificial-intelligence",
    "machine-learning",
    "large-language-models",
    "robotics",
    "computer-vision",
    "ai-research",
    "developer-tools"
]

FEED_CATEGORIES = [
    "AI Industry",
    "Latest Releases",
    "Research",
    "Developer Updates"
]


def process_article(title: str, intro: str, source: str):
    prompt = f"""
Classify this AI article for TokenTrail.

Title: {title}
Introduction: {intro[:1200]}
Source: {source}

Return exactly one valid JSON object with these fields and no other text:
{{
    "is_relevant": true,
    "topic_category": "machine-learning",
    "feed_category": "Research",
    "summary": "A concise summary of the article."
}}

Rules:
- Only accept content genuinely related to AI.
- AI Industry: company, market, policy, funding, acquisition, partnership, leadership, regulation, lawsuit, or business/deployment news about AI. Examples: Anthropic funding; OpenAI partnership; AI policy changes.
- Latest Releases: announcement of a newly released or newly available AI model, model version, app, product, platform, API, or major software release. Do not use this for general company news or academic papers.
- Research: academic findings or technical AI research about new methods, experiments, benchmarks, datasets, theories, or techniques. Examples: machine unlearning, a new training technique, benchmark results, a research paper.
- Developer Updates: practical ecosystem updates for developers, such as SDK/API/framework/library/tool releases, open-source repositories, documentation, developer tooling, or runtime changes.
- If the title and introduction conflict, use the most specific content.
- Prefer Research for new technical techniques or experiments, even when a company published them.
- Prefer Latest Releases for a named model or product release, not for a research paper.
- Prefer AI Industry for company/business news without a named model or developer release.
- topic_category must be one of: {", ".join(TOPIC_CATEGORIES)}
- feed_category must be one of: {", ".join(FEED_CATEGORIES)}
- Summary must be 2-3 concise sentences.
- Do not invent facts.
- If irrelevant, set is_relevant to false and summary to an empty string.
"""

    result = generate_json(prompt)

    if not isinstance(result, dict):
        raise ValueError("Invalid AI response")

    if result.get("is_relevant") is not True:
        if "is_relevant" not in result:
            raise ValueError("Invalid AI response")
        return {
            "is_relevant": False,
            "topic_category": None,
            "feed_category": None,
            "summary": ""
        }

    topic = result.get("topic_category")
    feed = result.get("feed_category")
    summary = result.get("summary")

    if topic not in TOPIC_CATEGORIES:
        raise ValueError("Invalid topic category")

    if feed not in FEED_CATEGORIES:
        raise ValueError("Invalid feed category")

    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Invalid article summary")

    return {
        "is_relevant": True,
        "topic_category": topic,
        "feed_category": feed,
        "summary": summary.strip()[:500]
    }
