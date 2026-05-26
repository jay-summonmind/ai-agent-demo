from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import httpx
from fastapi import HTTPException

from app.core.config import settings
from app.schemas.liveavatar import HeyGenStreamingTokenResponse, LiveAvatarActiveSession, LiveAvatarSessionRequest, LiveAvatarSessionResponse
from app.services.settings.service import SettingsService


class LiveAvatarService:
    def __init__(self) -> None:
        self.settings_service = SettingsService()
        self.active_sessions: dict[str, LiveAvatarActiveSession] = {}

    async def create_session(self, payload: LiveAvatarSessionRequest) -> LiveAvatarSessionResponse:
        saved = await self.settings_service.get_settings()
        api_key = saved.liveavatar_api_key or settings.liveavatar_api_key
        avatar_id = payload.avatar_id or saved.avatar_id or settings.liveavatar_avatar_id
        session_id = payload.session_id or f"la_{uuid4().hex}"
        context_id = payload.context_id or saved.liveavatar_context_id or settings.liveavatar_context_id
        voice_id = payload.voice_id or saved.voice_id or settings.liveavatar_voice_id

        if not saved.enable_liveavatar:
            raise HTTPException(status_code=400, detail="LiveAvatar is disabled in AI Settings.")
        if not api_key:
            raise HTTPException(status_code=401, detail="Invalid API key: configure LIVEAVATAR_API_KEY or add it in AI Settings.")
        if not avatar_id:
            raise HTTPException(status_code=400, detail="Avatar ID is required.")
        if not context_id:
            raise HTTPException(
                status_code=400,
                detail="LiveAvatar context_id is required. Set liveavatar_context_id in AI Settings or pass it in the create-session request.",
            )

        payload_data = {
            "avatar_id": avatar_id,
            "context_id": context_id,
            "is_sandbox": saved.liveavatar_sandbox,
            "type": "DEFAULT",
            "orientation": "horizontal",
        }
        if voice_id and voice_id != "default-voice":
            payload_data["voice_id"] = voice_id

        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(
                    f"{settings.liveavatar_base_url}/v2/embeddings",
                    headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
                    json=payload_data,
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise self._liveavatar_error(exc) from exc
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail=f"Could not reach LiveAvatar API: {exc}") from exc

        try:
            body = response.json()
        except ValueError as exc:
            raise HTTPException(status_code=502, detail="LiveAvatar API returned an invalid JSON response.") from exc
        data = body.get("data", body)
        embed_url = data.get("url") or data.get("embed_url")
        if not embed_url:
            raise HTTPException(status_code=502, detail="LiveAvatar API did not return an embed URL.")

        active = LiveAvatarActiveSession(
            session_id=session_id,
            context_id=context_id,
            embed_url=embed_url,
            avatar_id=avatar_id,
            is_sandbox=saved.liveavatar_sandbox,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.active_sessions[session_id] = active
        return LiveAvatarSessionResponse(context_id=context_id, embed_url=embed_url, avatar_id=avatar_id)

    def latest_session(self) -> LiveAvatarActiveSession | None:
        if not self.active_sessions:
            return None
        return max(self.active_sessions.values(), key=lambda session: session.created_at)

    async def create_heygen_streaming_token(self) -> HeyGenStreamingTokenResponse:
        saved = await self.settings_service.get_settings()
        api_key = saved.liveavatar_api_key or settings.liveavatar_api_key
        avatar_id = saved.avatar_id or settings.liveavatar_avatar_id
        voice_id = saved.voice_id or settings.liveavatar_voice_id
        context_id = saved.liveavatar_context_id or settings.liveavatar_context_id

        if not saved.enable_liveavatar:
            raise HTTPException(status_code=400, detail="HeyGen/LiveAvatar is disabled in AI Settings.")
        if not api_key:
            raise HTTPException(status_code=401, detail="Configure your LiveAvatar API key in AI Settings.")
        if not avatar_id or avatar_id == "default-avatar":
            raise HTTPException(status_code=400, detail="Configure a valid LiveAvatar avatar ID in AI Settings.")
        if not voice_id or voice_id == "default-voice":
            raise HTTPException(status_code=400, detail="Configure a valid LiveAvatar voice ID in AI Settings.")
        if not context_id:
            raise HTTPException(status_code=400, detail="Configure a valid LiveAvatar context ID in AI Settings.")

        payload_data = {
            "avatar_id": avatar_id,
            "avatar_persona": {
                "voice_id": voice_id,
                "context_id": context_id,
                "language": "en",
                "stt_config": {
                    "provider": "deepgram",
                },
            },
            "mode": "FULL",
            "is_sandbox": saved.liveavatar_sandbox,
            "video_settings": {
                "quality": "high",
                "encoding": "H264",
            },
            "max_session_duration": 1200,
            "interactivity_type": "CONVERSATIONAL",
            "dynamic_variables": {
                "support_service": "EV charger support",
            },
        }

        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(
                    f"{settings.liveavatar_base_url}/v1/sessions/token",
                    headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
                    json=payload_data,
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise self._liveavatar_session_error(exc) from exc
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail=f"Could not reach LiveAvatar API: {exc}") from exc

        try:
            body = response.json()
        except ValueError as exc:
            raise HTTPException(status_code=502, detail="LiveAvatar API returned an invalid JSON response.") from exc

        data = body.get("data", body)
        token = data.get("session_token") or data.get("token") or data.get("access_token")
        liveavatar_session_id = data.get("session_id")
        if not token:
            raise HTTPException(status_code=502, detail="LiveAvatar API did not return a session token.")

        return HeyGenStreamingTokenResponse(
            token=token,
            liveavatar_session_id=liveavatar_session_id or f"la_{uuid4().hex}",
            avatar_id=avatar_id,
            voice_id=voice_id,
            context_id=context_id,
        )

    def _liveavatar_session_error(self, exc: httpx.HTTPStatusError) -> HTTPException:
        status_code = exc.response.status_code
        detail = self._response_detail(exc.response)
        lower_detail = detail.lower()

        if status_code == 401 or "invalid api key" in lower_detail:
            return HTTPException(
                status_code=401,
                detail="Invalid LiveAvatar API key. Use the key from app.liveavatar.com developers page, not the old HeyGen Interactive Avatar key.",
            )
        if status_code == 403:
            return HTTPException(status_code=403, detail="This LiveAvatar key does not have permission to start avatar sessions.")
        if status_code == 400 and "sandbox" in lower_detail and "avatar" in lower_detail:
            return HTTPException(
                status_code=400,
                detail="This LiveAvatar avatar is not supported in sandbox mode. Turn Sandbox off in Admin settings, or choose a sandbox-supported public avatar from LiveAvatar.",
            )
        if status_code == 404 or "avatar" in lower_detail and "not found" in lower_detail:
            return HTTPException(status_code=404, detail="LiveAvatar avatar ID not found or not available in this workspace.")
        if status_code == 400 and "context" in lower_detail:
            return HTTPException(status_code=400, detail="LiveAvatar context ID is invalid or missing.")
        if status_code == 400 and "voice" in lower_detail:
            return HTTPException(status_code=400, detail="LiveAvatar voice ID is invalid or missing.")
        if status_code == 429:
            return HTTPException(status_code=429, detail="LiveAvatar rate limit or concurrent session limit reached. Close old sessions or retry shortly.")
        return HTTPException(status_code=status_code, detail=f"LiveAvatar API error: {detail}")

    def _heygen_error(self, exc: httpx.HTTPStatusError) -> HTTPException:
        status_code = exc.response.status_code
        detail = self._response_detail(exc.response)
        lower_detail = detail.lower()

        if status_code == 401 or "invalid api key" in lower_detail:
            return HTTPException(
                status_code=401,
                detail="Invalid HeyGen API key. In Admin settings, paste the HeyGen API key from app.heygen.com/settings?nav=API, not the old LiveAvatar embed key.",
            )
        if status_code == 403:
            return HTTPException(status_code=403, detail="This HeyGen key does not have Interactive Avatar/Streaming API access.")
        if status_code == 429:
            return HTTPException(status_code=429, detail="HeyGen rate limit or concurrent session limit reached. Close old sessions or retry shortly.")
        return HTTPException(status_code=status_code, detail=f"HeyGen API error: {detail}")

    def _liveavatar_error(self, exc: httpx.HTTPStatusError) -> HTTPException:
        status_code = exc.response.status_code
        detail = self._response_detail(exc.response)
        lower_detail = detail.lower()

        if status_code == 401:
            return HTTPException(status_code=401, detail="Invalid API key.")
        if status_code == 403:
            return HTTPException(status_code=403, detail="Insufficient permissions for LiveAvatar embeddings.")
        if status_code == 400 and "context id not found" in lower_detail:
            return HTTPException(
                status_code=400,
                detail="LiveAvatar context_id is invalid or missing. Configure a valid LiveAvatar context_id in AI Settings and retry.",
            )
        if status_code == 404 or "avatar" in lower_detail and "not found" in lower_detail:
            return HTTPException(status_code=404, detail="Avatar not found.")
        if status_code == 429:
            return HTTPException(status_code=429, detail="LiveAvatar rate limit exceeded. Please retry shortly.")
        return HTTPException(status_code=status_code, detail=f"LiveAvatar API error: {detail}")

    def _response_detail(self, response: httpx.Response) -> str:
        try:
            payload = response.json()
        except ValueError:
            return response.text[:500]

        if isinstance(payload, dict):
            if payload.get("message") and payload.get("message") != "Bad request error":
                return str(payload.get("message"))[:500]
            data = payload.get("data")
            if isinstance(data, list):
                details = [str(item.get("message", item)) for item in data]
                return "; ".join(details)[:500]
            detail = payload.get("detail") or payload.get("error") or payload.get("message")
            return str(detail)[:500]

        return str(payload)[:500]
    
