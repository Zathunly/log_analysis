import redis.asyncio as redis
import uuid
from datetime import datetime
import httpx

FAILED_ATTEMPT_PREFIX = "failed_login:"
MAX_ATTEMPTS = 100
LOCKOUT_TIME = 30
WEBHOOK_URL = "http://localhost:8080/auth/webhook"


def get_failed_attempts_key(email: str) -> str:
    return f"{FAILED_ATTEMPT_PREFIX}{email}"


async def send_webhook(payload: dict):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(WEBHOOK_URL, json=payload)
            response.raise_for_status()
        except Exception as e:
            print(f"Webhook call failed: {e}")


async def increment_failed_attempts(redis, email: str, context: dict) -> int:
    key = get_failed_attempts_key(email)
    count = await redis.incr(key)

    if count == 1:
        await redis.expire(key, LOCKOUT_TIME)

    if count >= MAX_ATTEMPTS:
        payload = {
            "alert_id": str(uuid.uuid4()),
            "severity": context.get("severity", "high"),
            "title": f"[Key Vault] {context.get('title', 'Login Failure')}",
            "source_ip": context.get("ip_address", "unknown"),
            "target_host": context.get("target_host", "unknown"),
            "target_ip": context.get("target_ip", "unknown"),
            "service": context.get("service", "UnknownBrowser"),
            "details": context.get("details", f"Multiple failed login attempts for {email}"),
            "timestamp": datetime.utcnow().isoformat(),
            "rule_id": context.get("rule_id", "login-failure-threshold")
        }
        await send_webhook(payload)

    return count


async def clear_failed_attempts(redis, email: str):
    await redis.delete(get_failed_attempts_key(email))

async def is_locked_out(redis, email: str) -> bool:
    key = get_failed_attempts_key(email)
    count = await redis.get(key)
    return int(count or 0) >= MAX_ATTEMPTS
