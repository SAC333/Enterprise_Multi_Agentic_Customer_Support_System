from __future__ import annotations

from typing import Any

import httpx

from app.config import settings


def chat_completions(
    *,
    system_prompt: str,
    user_message: str,
    model: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 512,
) -> str:
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY (or GROK_API_KEY in .env) is not set")

    payload: dict[str, Any] = {
        "model": model or settings.groq_chat_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    }
    url = f"{settings.groq_base_url}/chat/completions"

    with httpx.Client(timeout=60.0) as client:
        response = client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError(f"Unexpected Groq response shape: {data!r}") from exc