from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from fastapi import BackgroundTasks

from app.schemas.ticket import TicketCreate, TicketResponse
from app.services.mail.service import MailService
from app.services.storage.json_store import JsonStore


class TicketService:
    def __init__(self) -> None:
        self.store = JsonStore("tickets.json")
        self.mail = MailService()

    async def list_tickets(self) -> list[TicketResponse]:
        return [TicketResponse(**row) for row in await self.store.read()]

    async def create_ticket(self, payload: TicketCreate, background_tasks: BackgroundTasks | None = None) -> TicketResponse:
        ticket = TicketResponse(
            **payload.model_dump(),
            ticket_id=f"EVT-{uuid4().hex[:8].upper()}",
            status="created",
            created_at=datetime.utcnow(),
        )
        await self.store.append(ticket.model_dump(mode="json"))
        if background_tasks:
            background_tasks.add_task(self.mail.send_ticket_created, ticket)
        return ticket
