from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any

from aea.config import Settings
from aea.logging_utils import write_admin_log


def verify_slack_signature(
    *,
    signing_secret: str,
    timestamp: str | None,
    body: bytes,
    signature: str | None,
    tolerance_seconds: int = 60 * 5,
) -> bool:
    if not timestamp or not signature:
        return False

    try:
        ts_int = int(timestamp)
    except ValueError:
        return False

    now = int(time.time())
    if abs(now - ts_int) > tolerance_seconds:
        return False

    base_string = b"v0:" + timestamp.encode("utf-8") + b":" + body
    digest = hmac.new(signing_secret.encode("utf-8"), base_string, hashlib.sha256).hexdigest()
    expected = "v0=" + digest

    return hmac.compare_digest(expected, signature)


def log_slack_event(settings: Settings, *, event: str, actor: str, payload: dict[str, Any]) -> None:
    write_admin_log(settings.admin_log_path, event=event, actor=actor, details={"slack": payload})
