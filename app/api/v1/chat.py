from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks

from app.schemas.chat import ChatMessageRequest, ChatMessageResponse, ChatSessionCreate, ChatSessionResponse
from app.services.ai.chat_service import ChatService

router = APIRouter()
chat_service = ChatService()


@router.post("/session", response_model=ChatSessionResponse)
async def create_session(payload: ChatSessionCreate) -> ChatSessionResponse:
    return await chat_service.create_session(payload)


@router.post("/message", response_model=ChatMessageResponse)
async def post_message(payload: ChatMessageRequest, background_tasks: BackgroundTasks) -> ChatMessageResponse:
    return await chat_service.handle_message(payload, background_tasks)
