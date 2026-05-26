from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class ChatSessionCreate(BaseModel):
    user_name: str | None = None
    channel: Literal["web", "avatar", "admin"] = "web"


class ChatSessionResponse(BaseModel):
    session_id: str
    greeting: str
    options: list[str]


class ChatMessageRequest(BaseModel):
    session_id: str
    message: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class ChatMessageResponse(BaseModel):
    session_id: str
    response: str
    current_step: str
    options: list[str] = Field(default_factory=list)
    state: dict[str, Any] = Field(default_factory=dict)
