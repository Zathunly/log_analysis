from fastapi import HTTPException, Request
from sqlalchemy.orm import Session
from fastapi import HTTPException
import requests

from ..helpers.redis_helpers import (
    is_locked_out,
    clear_failed_attempts,
    increment_failed_attempts,
    get_failed_attempts_key
)
from ..handlers import auth_handlers

async def handle_login_event(user, db: Session, redis, request: Request):
    email = user.email

    if await is_locked_out(redis, email):
        ttl = await redis.ttl(get_failed_attempts_key(email))
        count = await redis.get(get_failed_attempts_key(email))
        raise HTTPException(status_code=429, detail="Too many failed login attempts. Try again later.")

    try:
        result = auth_handlers.handle_login(user, db)
        await clear_failed_attempts(redis, email)
        return result

    except HTTPException as e:
        if e.status_code == 401:
            context = {
                "ip_address": request.client.host,
                "target_host": request.url.hostname,
                "target_ip": request.client.host,
                "service": request.headers.get("user-agent", "UnknownBrowser"),
                "details": f"Failed login attempt for {email}",
                "title": "Login Failure",
                "severity": "high",
                "rule_id": "login-failure-threshold"
            }
            await increment_failed_attempts(redis, email, context)
        raise

# ---- WEBHOOK HANDLER ----
# Jira Handler
def send_jira_request(headers: dict, jira_url: str, email: str, api_key: str, payload: dict):
    auth = (email, api_key)
    response = requests.post(
            jira_url,
            json=payload,
            auth=auth,
            headers=headers
        )
    return response.json()

# Slack Handler
def send_slack_request(headers: dict, slack_url: str, payload: dict):
    response = requests.post(
        slack_url,
        headers=headers,
        json=payload
    )
    return response.json()

# Format Jira Ticket Url:
def format_jira_url(jira_issue: dict) -> str:
    self_url = jira_issue.get("self", "")
    issue_key = jira_issue.get("key", "")

    if not self_url or not issue_key:
        raise ValueError("Missing issue url in Jira response")

    protocol_end = self_url.find("://") + 3
    domain_end = self_url.find("/", protocol_end)
    workspace = self_url[protocol_end:domain_end]

    return f"https://{workspace}/browse/{issue_key}"