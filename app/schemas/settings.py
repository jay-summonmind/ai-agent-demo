from __future__ import annotations

from pydantic import BaseModel, Field


class AISettings(BaseModel):
    openai_api_key: str | None = None
    liveavatar_api_key: str | None = None
    avatar_id: str = "default-avatar"
    voice_id: str = "default-voice"
    liveavatar_context_id: str | None = None
    liveavatar_sandbox: bool = True
    model: str = "gpt-4o-mini"
    temperature: float = Field(default=0.3, ge=0, le=2)
    max_tokens: int = Field(default=600, ge=64, le=4096)
    enable_openai: bool = False
    enable_liveavatar: bool = False
    enable_email: bool = True
