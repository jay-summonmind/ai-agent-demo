from __future__ import annotations

from uuid import uuid4

from fastapi import BackgroundTasks

from app.schemas.chat import ChatMessageRequest, ChatMessageResponse, ChatSessionCreate, ChatSessionResponse
from app.services.langgraph.state import SupportGraphState
from app.services.langgraph.workflow import EVSupportWorkflow


class ChatService:
    def __init__(self) -> None:
        self.workflow = EVSupportWorkflow()
        self.sessions: dict[str, SupportGraphState] = {}

    async def create_session(self, payload: ChatSessionCreate) -> ChatSessionResponse:
        session_id = f"ses_{uuid4().hex}"
        self.sessions[session_id] = SupportGraphState(session_id=session_id)
        name = f" {payload.user_name}" if payload.user_name else ""
        return ChatSessionResponse(
            session_id=session_id,
            greeting=f"Hello{name}. Welcome to EV Charger Support. Select a service to continue.",
            options=["Technical Support", "Warranty & Policy"],
        )

    async def handle_message(self, payload: ChatMessageRequest, background_tasks: BackgroundTasks) -> ChatMessageResponse:
        state = self.sessions.setdefault(payload.session_id, SupportGraphState(session_id=payload.session_id))
        if payload.message.lower().strip() == "start new request":
            state.current_step = "router"
            state.route = None
            state.warranty_action = None
            state.issue_type = None
            state.service_type = None
        return await self.workflow.run(state, payload.message, background_tasks)
