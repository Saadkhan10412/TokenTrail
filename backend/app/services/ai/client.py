
import json
import httpx
import re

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

    content = content.strip()
    content = re.sub(r"^```(?:json)?\s*", "", content, flags=re.I)
    content = re.sub(r"\s*```$", "", content)

    candidates = [content]
    depth = 0
    start = None
    in_string = False
    escaped = False

    for index, character in enumerate(content):
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue

        if character == '"':
            in_string = True
        elif character == "{":
            if depth == 0:
                start = index
            depth += 1
        elif character == "}" and depth > 0:
            depth -= 1
            if depth == 0 and start is not None:
                candidates.append(content[start:index + 1])

    result = None
    for candidate in candidates:
        try:
            result = json.loads(candidate)
            break
        except json.JSONDecodeError:
            continue

    if result is None:
        raise ValueError(f"No valid JSON object found: {content[:200]}")

    if not isinstance(result, dict):
        raise ValueError("AI response must be a JSON object")

    return result


def generate_json(prompt, temperature=0.1):
    if not settings.OPENROUTER_API_KEY:
        raise HTTPException(500, "OpenRouter API key is missing")

    models = list(dict.fromkeys(
        model.strip()
        for model in settings.OPENROUTER_MODELS.split(",")
        if model.strip().endswith(":free")
        and "baidu/" not in model.lower()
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
                            {
                                "role": "system",
                                "content": (
                                    "Respond with exactly one valid JSON object and "
                                    "no markdown, code fence, commentary, or reasoning."
                                )
                            },
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": temperature,
                        "max_tokens": 1800,
                        "reasoning": {"enabled": False},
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
