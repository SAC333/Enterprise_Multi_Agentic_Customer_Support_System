"""Build Groq API clients from .env settings (no terminal exports needed)."""

from __future__ import annotations

from typing import Any

import httpx

from app.config import settings


def groq_http_client(*, timeout: float = 60.0) -> httpx.Client:
    if not settings.groq_api_key:
        raise ValueError(
            "Set GROQ_API_KEY (or GROK_API_KEY) in .env before calling Groq"
        )
    return httpx.Client(
        base_url=settings.groq_base_url,
        timeout=timeout,
        headers={
            "Authorization": f"Bearer {settings.groq_api_key}",
            "Content-Type": "application/json",
        },
    )


def chat_completions(
    *,
    system_prompt: str,
    user_message: str,
    model: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 512,
    client: httpx.Client | None = None,
) -> str:
    payload: dict[str, Any] = {
        "model": model or settings.groq_chat_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    if client is not None:
        response = client.post("/chat/completions", json=payload)
    else:
        with groq_http_client() as session:
            response = session.post("/chat/completions", json=payload)

    response.raise_for_status()
    data = response.json()

    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError(f"Unexpected Groq response shape: {data!r}") from exc