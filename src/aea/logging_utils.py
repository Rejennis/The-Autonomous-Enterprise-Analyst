from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AdminLogEvent:
    event: str
    actor: str
    details: dict[str, Any]
    timestamp_utc: str


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_admin_log(path: str, *, event: str, actor: str, details: dict[str, Any]) -> None:
    log_event = AdminLogEvent(event=event, actor=actor, details=details, timestamp_utc=_utc_now_iso())

    log_path = Path(path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # One JSON object per line (easy to ingest later)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(log_event), ensure_ascii=False) + os.linesep)
