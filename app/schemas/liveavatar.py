from __future__ import annotations

from pydantic import BaseModel


class LiveAvatarSessionRequest(BaseModel):
    session_id: str | None = None
    avatar_id: str | None = None
    voice_id: str | None = None
    context_id: str | None = None


class LiveAvatarSessionResponse(BaseModel):
    context_id: str
    embed_url: str
    avatar_id: str


class LiveAvatarActiveSession(BaseModel):
    session_id: str
    context_id: str
    embed_url: str
    avatar_id: str
    is_sandbox: bool
    created_at: str


class HeyGenStreamingTokenResponse(BaseModel):
    token: str
    liveavatar_session_id: str
    avatar_id: str
    voice_id: str | None = None
    context_id: str
