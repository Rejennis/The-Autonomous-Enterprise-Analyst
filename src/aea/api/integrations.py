from __future__ import annotations

import json

from fastapi import APIRouter, Header, Request
from fastapi.responses import PlainTextResponse

from aea.config import load_settings
from aea.integrations.discord import log_discord_event
from aea.integrations.slack import log_slack_event, verify_slack_signature

router = APIRouter(prefix="/integrations")


@router.post("/slack/events")
async def slack_events(
    request: Request,
    x_slack_request_timestamp: str | None = Header(default=None),
    x_slack_signature: str | None = Header(default=None),
):
    settings = load_settings()
    body = await request.body()

    if not settings.slack_signing_secret:
        return PlainTextResponse("Slack not configured", status_code=501)

    ok = verify_slack_signature(
        signing_secret=settings.slack_signing_secret,
        timestamp=x_slack_request_timestamp,
        body=body,
        signature=x_slack_signature,
    )
    if not ok:
        return PlainTextResponse("invalid signature", status_code=401)

    payload = json.loads(body.decode("utf-8") or "{}")

    # URL verification
    if payload.get("type") == "url_verification":
        return {"challenge": payload.get("challenge")}

    log_slack_event(settings, event="slack_event", actor="slack", payload=payload)

    # Stub: Ack quickly. Real implementation would route to analysis pipeline.
    return {"ok": True}


@router.post("/slack/command")
async def slack_command(
    request: Request,
    x_slack_request_timestamp: str | None = Header(default=None),
    x_slack_signature: str | None = Header(default=None),
):
    settings = load_settings()
    body = await request.body()

    if not settings.slack_signing_secret:
        return PlainTextResponse("Slack not configured", status_code=501)

    ok = verify_slack_signature(
        signing_secret=settings.slack_signing_secret,
        timestamp=x_slack_request_timestamp,
        body=body,
        signature=x_slack_signature,
    )
    if not ok:
        return PlainTextResponse("invalid signature", status_code=401)

    # Slack sends application/x-www-form-urlencoded for slash commands.
    # We intentionally don't parse deeply here; just log and respond.
    log_slack_event(
        settings,
        event="slack_command",
        actor="slack",
        payload={"raw_body": body.decode("utf-8", errors="replace")},
    )

    return PlainTextResponse(
        "Command received. Use the /docs UI to upload a PDF to /analyze for now.",
        status_code=200,
    )


@router.post("/discord/webhook")
async def discord_webhook(request: Request):
    settings = load_settings()
    payload = await request.json()

    log_discord_event(settings, event="discord_webhook", actor="discord", payload=payload)

    # Stub response.
    return {"ok": True}
