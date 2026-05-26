from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks

from app.schemas.ticket import TicketCreate, TicketResponse
from app.services.tickets.service import TicketService

router = APIRouter()
service = TicketService()


@router.get("", response_model=list[TicketResponse])
async def list_tickets() -> list[TicketResponse]:
    return await service.list_tickets()


@router.post("/create", response_model=TicketResponse)
async def create_ticket(payload: TicketCreate, background_tasks: BackgroundTasks) -> TicketResponse:
    return await service.create_ticket(payload, background_tasks)
