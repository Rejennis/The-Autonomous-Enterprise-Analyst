from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None
    openai_model: str
    tavily_api_key: str | None
    log_level: str
    max_iterations: int

    slack_signing_secret: str | None
    slack_bot_token: str | None

    discord_bot_token: str | None
    discord_public_key: str | None

    admin_log_path: str


def load_settings() -> Settings:
    # Load from .env if present
    load_dotenv(override=False)

    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o"),
        tavily_api_key=os.getenv("TAVILY_API_KEY"),
        log_level=os.getenv("AEA_LOG_LEVEL", "INFO"),
        max_iterations=int(os.getenv("AEA_MAX_ITERATIONS", "6")),

        slack_signing_secret=os.getenv("SLACK_SIGNING_SECRET"),
        slack_bot_token=os.getenv("SLACK_BOT_TOKEN"),

        discord_bot_token=os.getenv("DISCORD_BOT_TOKEN"),
        discord_public_key=os.getenv("DISCORD_PUBLIC_KEY"),

        admin_log_path=os.getenv("AEA_ADMIN_LOG_PATH", "logs/admin.log"),
    )
