
import httpx
import json
from datetime import date, timedelta


def fetch_github_repos():
    since = date.today() - timedelta(days=14)

    groups = [
        {
            "name": "AI agents",
            "limit": 3,
            "topics": ["ai-agents"]
        },
        {
            "name": "LLMs",
            "limit": 2,
            "topics": ["llm"]
        },
        {
            "name": "Developer tools",
            "limit": 2,
            "topics": ["developer-tools"]
        },
        {
            "name": "Computer vision",
            "limit": 1,
            "topics": ["computer-vision"]
        },
        {
            "name": "Machine learning",
            "limit": 1,
            "topics": ["machine-learning"]
        },
        {
            "name": "General AI",
            "limit": 1,
            "topics": ["artificial-intelligence"]
        }
    ]

    candidates = {}
    seen = set()

    with httpx.Client(timeout=20) as client:
        for group in groups:
            candidates[group["name"]] = []

            for topic in group["topics"]:
                try:
                    response = client.get(
                        "https://api.github.com/search/repositories",
                        params={
                            "q": (
                                f"topic:{topic} created:>={since} "
                                "fork:false archived:false"
                            ),
                            "sort": "stars",
                            "order": "desc",
                            "per_page": 30
                        },
                        headers={
                            "Accept": "application/vnd.github+json",
                            "User-Agent": "TokenTrail/1.0"
                        }
                    )

                    response.raise_for_status()
                except httpx.HTTPError as error:
                    print(f"Could not fetch {group['name']}: {error}")
                    continue

                for repo in response.json().get("items", []):
                    name = repo["full_name"]

                    if name in seen:
                        continue

                    if repo["stargazers_count"] < 10:
                        continue

                    candidates[group["name"]].append({
                        "name": name,
                        "description": repo.get("description"),
                        "url": repo["html_url"],
                        "stars": repo["stargazers_count"],
                        "language": repo.get("language"),
                        "created_at": repo["created_at"],
                        "topics": repo.get("topics", []),
                        "category": group["name"]
                    })

    repos = []

    for group in groups:
        selected = candidates[group["name"]]
        selected.sort(
            key=lambda repo: (
                repo["stars"],
                repo["created_at"] or ""
            ),
            reverse=True
        )

        for repo in selected:
            if len([
                item for item in repos
                if item["category"] == group["name"]
            ]) >= group["limit"]:
                break

            if repo["name"] in seen:
                continue

            seen.add(repo["name"])
            repos.append(repo)

    repos.sort(key=lambda repo: repo["stars"], reverse=True)
    return repos[:10]

    return repos


if __name__ == "__main__":
    repos = fetch_github_repos()

    print(f"\nTOP REPOS: {len(repos)}")

    for repo in repos:
        print(json.dumps(repo, ensure_ascii=True))
