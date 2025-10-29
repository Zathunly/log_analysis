from pydantic import BaseModel, EmailStr
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class WebhookPayload(BaseModel):
    alert_id: str
    severity: str
    title: str
    source_ip: str
    target_host: str
    target_ip: str
    service: str
    details: str
    timestamp: datetime
    rule_id: str

