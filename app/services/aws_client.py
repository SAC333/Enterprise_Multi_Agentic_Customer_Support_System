"""AWS Bedrock was replaced by Groq. Use groq_client or llm instead."""

from app.services.groq_client import chat_completions

__all__ = ["chat_completions"]