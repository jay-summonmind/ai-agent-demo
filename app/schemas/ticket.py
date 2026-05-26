from __future__ import annotations

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field


ServiceType = Literal["in_house", "on_site", "extended_warranty", "general"]


class TicketCreate(BaseModel):
    session_id: str | None = None
    serial_number: str
    issue_type: str
    service_type: ServiceType
    customer_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    address: str | None = None
    city: str | None = None
    notes: str | None = None


class TicketResponse(TicketCreate):
    ticket_id: str
    status: str = "created"
    created_at: datetime = Field(default_factory=datetime.utcnow)
