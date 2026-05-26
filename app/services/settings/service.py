from __future__ import annotations

import base64
import json
from pathlib import Path

import aiofiles

from app.core.config import settings
from app.schemas.settings import AISettings


class SettingsService:
    async def get_settings(self) -> AISettings:
        path = Path(settings.settings_file)
        if not path.exists():
            return AISettings()
        async with aiofiles.open(path, "r", encoding="utf-8") as file:
            raw = json.loads(await file.read())
        for key in ("openai_api_key", "liveavatar_api_key"):
            if raw.get(key):
                raw[key] = self._decode(raw[key])
        return AISettings(**raw)

    async def save_settings(self, payload: AISettings) -> AISettings:
        path = Path(settings.settings_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = payload.model_dump()
        for key in ("openai_api_key", "liveavatar_api_key"):
            if data.get(key):
                data[key] = self._encode(data[key])
        async with aiofiles.open(path, "w", encoding="utf-8") as file:
            await file.write(json.dumps(data, indent=2))
        return payload

    def _encode(self, value: str) -> str:
        return base64.urlsafe_b64encode(value.encode()).decode()

    def _decode(self, value: str) -> str:
        try:
            return base64.urlsafe_b64decode(value.encode()).decode()
        except Exception:
            return value
