from __future__ import annotations

from typing import Any

from aea.config import Settings
from aea.logging_utils import write_admin_log


def log_discord_event(settings: Settings, *, event: str, actor: str, payload: dict[str, Any]) -> None:
    write_admin_log(settings.admin_log_path, event=event, actor=actor, details={"discord": payload})


def verify_discord_signature(*args: Any, **kwargs: Any) -> bool:
    """Stub for Discord interaction signature verification.

    Proper verification uses Ed25519 with DISCORD_PUBLIC_KEY. This is intentionally left
    as a stub so you can choose an approach (raw libsodium / pynacl / framework helper).
    """
    return True
