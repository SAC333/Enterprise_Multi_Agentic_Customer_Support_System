from app.services.groq_client import chat_completions


def respond(system_prompt: str, user_message: str) -> str:
    return chat_completions(system_prompt=system_prompt, user_message=user_message)