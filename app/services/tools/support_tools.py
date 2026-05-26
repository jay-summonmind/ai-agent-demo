from __future__ import annotations

from fastapi import BackgroundTasks

from app.schemas.ticket import TicketCreate, TicketResponse
from app.schemas.warranty import WarrantyResponse
from app.services.storage.json_store import JsonStore
from app.services.tickets.service import TicketService
from app.services.troubleshooting.service import TroubleshootingService
from app.services.warranty.service import WarrantyService


class SupportTools:
    def __init__(self) -> None:
        self.warranty = WarrantyService()
        self.troubleshooting = TroubleshootingService()
        self.tickets = TicketService()
        self.centers = JsonStore("service_centers.json")

    async def validate_serial_number(self, serial_number: str) -> bool:
        return await self.warranty.validate_serial_number(serial_number)

    async def check_warranty(self, serial_number: str) -> WarrantyResponse:
        return await self.warranty.check_warranty(serial_number)

    async def fetch_troubleshooting_steps(self, issue_type: str) -> list[str]:
        return await self.troubleshooting.fetch_steps(issue_type)

    async def find_service_center(self, city: str) -> dict | None:
        rows = await self.centers.read()
        return next((row for row in rows if row["city"].lower() == city.lower()), None)

    async def create_service_ticket(self, payload: TicketCreate, background_tasks: BackgroundTasks | None = None) -> TicketResponse:
        return await self.tickets.create_ticket(payload, background_tasks)
