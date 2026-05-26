from __future__ import annotations

from typing import Any
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel, Field

from app.schemas.chat import ChatMessageRequest
from app.services.ai.chat_service import ChatService

router = APIRouter()
chat_service = ChatService()


class OpenAIMessage(BaseModel):
    role: str
    content: str | list[dict[str, Any]] | None = None


class OpenAIChatCompletionRequest(BaseModel):
    model: str = "ev-support-workflow"
    messages: list[OpenAIMessage] = Field(default_factory=list)
    stream: bool = False
    user: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


def _message_text(content: str | list[dict[str, Any]] | None) -> str:
    if isinstance(content, str):
        return content.strip()
    if not content:
        return ""

    parts: list[str] = []
    for item in content:
        if item.get("type") == "text" and isinstance(item.get("text"), str):
            parts.append(item["text"])
    return " ".join(parts).strip()


def _last_user_message(messages: list[OpenAIMessage]) -> str:
    for message in reversed(messages):
        if message.role == "user":
            text = _message_text(message.content)
            if text:
                return text
    return "Technical Support"


@router.post("/v1/chat/completions")
async def liveavatar_chat_completions(payload: OpenAIChatCompletionRequest, background_tasks: BackgroundTasks) -> dict[str, Any]:
    session_id = payload.metadata.get("session_id") or payload.user or "liveavatar_voice_session"
    response = await chat_service.handle_message(
        ChatMessageRequest(session_id=str(session_id), message=_last_user_message(payload.messages)),
        background_tasks,
    )

    content = response.response
    if response.options:
        content = f"{content}\n\nOptions: {', '.join(response.options)}"

    completion_id = f"chatcmpl_{uuid4().hex}"
    return {
        "id": completion_id,
        "object": "chat.completion",
        "created": 0,
        "model": payload.model,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": content,
                },
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        },
    }
