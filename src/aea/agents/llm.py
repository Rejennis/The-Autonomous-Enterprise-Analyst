from __future__ import annotations

from langchain_openai import ChatOpenAI

from aea.config import Settings


def get_chat_model(settings: Settings) -> ChatOpenAI:
    if not settings.openai_api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Create a .env from .env.example and set OPENAI_API_KEY."
        )

    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0.2,
    )
