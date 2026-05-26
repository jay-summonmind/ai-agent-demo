from __future__ import annotations

from typing import Optional

from fastapi import APIRouter

from app.schemas.liveavatar import HeyGenStreamingTokenResponse, LiveAvatarActiveSession, LiveAvatarSessionRequest, LiveAvatarSessionResponse
from app.services.liveavatar.service import LiveAvatarService

router = APIRouter()
service = LiveAvatarService()


@router.post("/create-session", response_model=LiveAvatarSessionResponse)
async def create_session(payload: LiveAvatarSessionRequest) -> LiveAvatarSessionResponse:
    return await service.create_session(payload)


@router.get("/active-session", response_model=Optional[LiveAvatarActiveSession])
async def active_session() -> LiveAvatarActiveSession | None:
    return service.latest_session()


@router.post("/heygen-token", response_model=HeyGenStreamingTokenResponse)
async def heygen_token() -> HeyGenStreamingTokenResponse:
    return await service.create_heygen_streaming_token()
