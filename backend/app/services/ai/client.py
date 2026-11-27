
import json
import httpx

from fastapi import HTTPException
from app.config import settings

URL = "https://openrouter.ai/api/v1/chat/completions"


def parse_json(content):
    if isinstance(content, list):
        content = "".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict)
        )

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Empty AI response content")

    start = content.find("{")
    end = content.rfind("}")

    if start == -1 or end == -1:
        raise ValueError(f"No JSON object found: {content[:200]}")

    result = json.loads(content[start:end + 1])

    if not isinstance(result, dict):
        raise ValueError("AI response must be a JSON object")

    return result


def generate_json(prompt):
    if not settings.OPENROUTER_API_KEY:
        raise HTTPException(500, "OpenRouter API key is missing")

    models = list(dict.fromkeys(
        model.strip()
        for model in settings.OPENROUTER_MODELS.split(",")
        if model.strip().endswith(":free")
    ))

    if not models:
        raise HTTPException(500, "No free OpenRouter models configured")

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    with httpx.Client(timeout=60) as client:
        for model in models:
            try:
                response = client.post(
                    URL,
                    headers=headers,
                    json={
                        "model": model,
                        "messages": [
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.2,
                        "max_tokens": 2500,
                        "response_format": {"type": "json_object"}
                    }
                )

                if response.is_error:
                    raise RuntimeError(
                        f"HTTP {response.status_code}: {response.text[:300]}"
                    )

                data = response.json()
                choices = data.get("choices", [])

                if not choices:
                    raise ValueError(f"No choices returned: {str(data)[:300]}")

                message = choices[0].get("message", {})
                content = message.get("content")

                if not content:
                    raise ValueError(
                        f"Empty content. Finish reason: "
                        f"{choices[0].get('finish_reason')}. "
                        f"Message fields: {list(message.keys())}"
                    )

                result = parse_json(content)

                print(f"AI model used: {model}")
                return result

            except (
                httpx.HTTPError,
                RuntimeError,
                ValueError,
                KeyError,
                IndexError
            ) as error:
                print(f"Model failed: {model} - {error}")

                if "429" in str(error):
                    print("OpenRouter rate limit reached. Stopping retries.")
                    break

    raise HTTPException(
        status_code=503,
        detail="All configured free models failed. Retry later."
    )
