from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import chat, liveavatar, liveavatar_llm, settings, tickets, warranty

api_router = APIRouter()
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
api_router.include_router(warranty.router, prefix="/warranty", tags=["warranty"])
api_router.include_router(liveavatar.router, prefix="/liveavatar", tags=["liveavatar"])
api_router.include_router(liveavatar_llm.router, prefix="/liveavatar-llm", tags=["liveavatar-llm"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])
