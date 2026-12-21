
import httpx
import json
from datetime import date, timedelta


def fetch_github_repos():
    since = date.today() - timedelta(days=14)

    queries = [
        f"topic:ai-agents created:>={since} fork:false archived:false",
        f"topic:llm created:>={since} fork:false archived:false",
        f"topic:developer-tools created:>={since} fork:false archived:false",
        f"topic:machine-learning created:>={since} fork:false archived:false",
        f"topic:computer-vision created:>={since} fork:false archived:false",
        f"topic:artificial-intelligence created:>={since} fork:false archived:false",
        f"AI API created:>={since} fork:false archived:false",
        f"reverse engineering AI created:>={since} fork:false archived:false",
    ]

    candidates = []
    seen = set()

    with httpx.Client(timeout=20) as client:
        for query in queries:
            try:
                response = client.get(
                    "https://api.github.com/search/repositories",
                    params={
                        "q": query,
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
                print(f"Could not fetch AI repositories: {error}")
                continue

            for repo in response.json().get("items", []):
                name = repo["full_name"]

                if name in seen:
                    continue

                if repo["stargazers_count"] < 10:
                    continue

                seen.add(name)
                candidates.append({
                    "name": name,
                    "description": repo.get("description"),
                    "url": repo["html_url"],
                    "stars": repo["stargazers_count"],
                    "language": repo.get("language"),
                    "created_at": repo["created_at"],
                    "topics": repo.get("topics", []),
                    "category": "AI"
                })

    candidates.sort(
        key=lambda repo: (
            repo["stars"],
            repo["created_at"] or ""
        ),
        reverse=True
    )
    return candidates[:10]


if __name__ == "__main__":
    repos = fetch_github_repos()

    print(f"\nTOP REPOS: {len(repos)}")

    for repo in repos:
        print(json.dumps(repo, ensure_ascii=True))
