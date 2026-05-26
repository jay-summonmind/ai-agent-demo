from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import api_router
from app.core.config import settings
from app.websocket.routes import websocket_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="EV Charger AI Support API",
        version="1.0.0",
        description="AI support platform for EV charger troubleshooting, warranty, tickets, LiveAvatar embeds, and WebRTC signaling.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router, prefix="/api")
    app.include_router(websocket_router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "ev-ai-support"}

    return app


app = create_app()



# OPENAI_API_KEY = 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
# hey gen api key = sk_V2_hgu_kUBlRzW4aYY_1qxD94zogkYqLwYaJrd1F1WHAfrw3mWZ