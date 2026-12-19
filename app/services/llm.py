"""Groq chat and local (free) embedding helpers."""

from __future__ import annotations

from functools import lru_cache

from app.config import settings
from app.services.groq_client import chat_completions


@lru_cache(maxsize=1)
def _embedding_model():
    from fastembed import TextEmbedding

    return TextEmbedding(model_name=settings.embedding_model)


def respond(
    system_prompt: str,
    user_message: str,
    *,
    model: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 512,
) -> str:
    return chat_completions(
        system_prompt=system_prompt,
        user_message=user_message,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
    )


def embed(text: str) -> list[float]:
    """Local ONNX embeddings via fastembed (no API key, runs on your machine)."""
    # Pinecone's client requires plain Python float, not numpy float32.
    vector = [float(v) for v in next(_embedding_model().embed([text]))]
    if len(vector) != settings.embedding_dimensions:
        raise RuntimeError(
            f"Embedding dimension {len(vector)} != "
            f"EMBEDDING_DIMENSIONS={settings.embedding_dimensions}"
        )
    return vector