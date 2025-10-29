import os
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .handlers import auth_handlers
from .schemas import schemas
from .database.database import get_db, get_redis
import httpx
from .events import event_handlers

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=schemas.Token)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    return auth_handlers.handle_register(user, db)

@router.post("/login", response_model=schemas.Token)
async def login(
    user: schemas.UserLogin,
    request: Request,
    db: Session = Depends(get_db),
    redis = Depends(get_redis)
):
    return await event_handlers.handle_login_event(user, db, redis, request)

@router.post("/webhook")
async def receive_webhook(payload: schemas.WebhookPayload):
    # Jira Config
    JIRA_URL = os.getenv('JIRA_URL')
    EMAIL = os.getenv('EMAIL')
    JIRA_API_KEY = os.getenv('JIRA_API_KEY')
    JIRA_HEADERS = {
        "Accept": "application/json", 
        "Content-Type": "application/json"
    }

    # Slack Config
    SLACK_URL = os.getenv('SLACK_URL')
    SLACK_BOT_TOKEN = os.getenv('SLACK_BOT_TOKEN')
    SLACK_HEADERS= {
        "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
        "Content-Type": "application/json; charset=utf-8"
    }

    try:
        # Jira Payload
        jira_payload = {
            "fields": {
                "project": { "key": "TMAS" },
                "summary": payload.title,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": payload.details + " via " + payload.service
                                }
                            ]
                        }
                    ]
                },
                "issuetype": { "name": "Task" }
            }
        }

        # Jira Response -> Dict:
        jira_response = event_handlers.send_jira_request(JIRA_HEADERS, JIRA_URL, EMAIL, JIRA_API_KEY, jira_payload)

        # Slack Payload
        slack_payload = {
            "channel": os.getenv('SLACK_CHANNEL_ID'),  
            "text": f"🚨 Security Alert: {payload.title}",
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"🚨 Security Alert: {payload.title}"
                    }
                },
                {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*Alert ID:*\n{payload.alert_id}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*Severity:*\n{payload.severity}"
                    }
                ]
                },
                {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*Source IP:*\n{payload.source_ip}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*Target:*\n{payload.target_host} ({payload.target_ip})"
                    }
                ]
                },
                {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Details:*\n {payload.details} via {payload.service} [<{event_handlers.format_jira_url(jira_response)}|Ticket>]" # Convert Jira Response To Ticket URL
                }
                },
                {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "👉 <@Nghia> Please investigate this alert!"
                }
                },
                {
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": f"Alert triggered at {payload.timestamp} | Rule ID: {payload.rule_id}"
                        }
                    ]
                }
            ]
        }

        # Slack response -> Dict
        event_handlers.send_slack_request(SLACK_HEADERS, SLACK_URL, slack_payload)

    except httpx.HTTPStatusError as e:
        return {"error": str(e), "response": e.response.text}
    