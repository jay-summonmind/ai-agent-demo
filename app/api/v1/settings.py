from __future__ import annotations

from fastapi import APIRouter

from app.schemas.settings import AISettings
from app.services.settings.service import SettingsService

router = APIRouter()
service = SettingsService()


@router.get("", response_model=AISettings)
async def get_settings() -> AISettings:
    return await service.get_settings()


@router.post("", response_model=AISettings)
async def update_settings(payload: AISettings) -> AISettings:
    return await service.save_settings(payload)
