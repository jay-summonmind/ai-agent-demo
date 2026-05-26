from __future__ import annotations

from fastapi import BackgroundTasks

from app.schemas.chat import ChatMessageResponse
from app.schemas.ticket import TicketCreate
from app.services.langgraph.state import SupportGraphState
from app.services.tools.support_tools import SupportTools
from app.services.troubleshooting.service import TroubleshootingService


class EVSupportWorkflow:
    def __init__(self) -> None:
        self.tools = SupportTools()
        self.troubleshooting = TroubleshootingService()

    async def run(self, state: SupportGraphState, message: str, background_tasks: BackgroundTasks | None = None) -> ChatMessageResponse:
        state.memory.append({"role": "user", "content": message})
        normalized = message.lower().strip()

        if state.current_step in {"greeting", "router"}:
            return await self._router(state, normalized)
        if state.current_step == "technical_issue":
            return await self._technical_issue(state, message)
        if state.current_step == "troubleshooting":
            return await self._troubleshooting_result(state, normalized)
        if state.current_step == "repair_choice":
            return await self._repair_choice(state, normalized)
        if state.current_step == "warranty_menu":
            return await self._warranty_choice(state, normalized)
        if state.current_step == "awaiting_serial_number":
            return await self._serial(state, message)
        if state.current_step == "awaiting_policy_download":
            return await self._policy_download_choice(state, normalized)
        if state.current_step == "awaiting_extended_warranty_email":
            state.current_step = "completed"
            return self._reply(state, "Thanks. The requested warranty details will be emailed to you shortly.", ["Start New Request"])
        if state.current_step == "awaiting_address":
            state.address = message
            state.current_step = "awaiting_email"
            return self._reply(state, "Please share your email so I can send the service confirmation.", [])
        if state.current_step == "awaiting_city":
            return await self._city(state, message)
        if state.current_step == "awaiting_email":
            return await self._create_ticket(state, message, background_tasks)
        if state.current_step == "warranty":
            return await self._serial(state, message)

        return self._reply(state, "Thanks. Your support flow is complete. Select a service if you need more help.", ["Technical Support", "Warranty & Policy"])

    async def _router(self, state: SupportGraphState, normalized: str) -> ChatMessageResponse:
        if "technical" in normalized or "charging" in normalized or "support" in normalized:
            state.route = "technical_support"
            state.warranty_action = None
            state.current_step = "technical_issue"
            return self._reply(state, "Please select or describe the issue you are facing.", ["No Charging", "Slow Charging", "Physically Damaged", "Charger Not Working", "Fan Issue"])
        if "warranty" in normalized or "policy" in normalized:
            state.route = "warranty"
            state.current_step = "warranty_menu"
            return self._reply(state, "Please select a warranty service.", ["Product Warranty Status", "Product Warranty Policy", "Extended Warranty Service"])
        if "service" in normalized or "repair" in normalized:
            state.route = "repair"
            state.warranty_action = None
            state.current_step = "repair_choice"
            return self._reply(state, "Would you prefer in-house service or on-site service?", ["In-house Service", "On-site Service"])
        state.current_step = "router"
        return self._reply(state, "Select a service to continue.", ["Technical Support", "Warranty & Policy"])

    async def _warranty_choice(self, state: SupportGraphState, normalized: str) -> ChatMessageResponse:
        state.route = "warranty"
        if "policy" in normalized:
            state.warranty_action = "policy"
            state.current_step = "awaiting_policy_download"
            return self._reply(
                state,
                "Product warranty policy: standard charger warranty covers eligible manufacturing defects during the active warranty period. Would you like a copy by email?",
                ["Yes, send policy", "No, thanks"],
            )
        if "extend" in normalized:
            state.warranty_action = "extended"
            state.current_step = "awaiting_serial_number"
            return self._reply(state, "Please enter your charger serial number to check extended warranty eligibility.", [])
        state.warranty_action = "status"
        state.current_step = "awaiting_serial_number"
        return self._reply(state, "Please enter your charger serial number to check product warranty status.", [])

    async def _policy_download_choice(self, state: SupportGraphState, normalized: str) -> ChatMessageResponse:
        if normalized.startswith("yes") or "send" in normalized or "email" in normalized:
            state.current_step = "awaiting_extended_warranty_email"
            return self._reply(state, "Please enter the email address where I should send the warranty policy.", [])
        state.current_step = "completed"
        return self._reply(state, "No problem. Select another service if you need more help.", ["Technical Support", "Warranty & Policy"])

    async def _technical_issue(self, state: SupportGraphState, message: str) -> ChatMessageResponse:
        state.issue_type = await self.troubleshooting.classify_issue(message)
        steps = await self.tools.fetch_troubleshooting_steps(state.issue_type)
        state.current_step = "troubleshooting"
        response = "Let's try these checks:\n" + "\n".join(f"{index + 1}. {step}" for index, step in enumerate(steps)) + "\n\nDid this resolve the issue?"
        return self._reply(state, response, ["Yes, resolved", "No, need repair"])

    async def _troubleshooting_result(self, state: SupportGraphState, normalized: str) -> ChatMessageResponse:
        if normalized.startswith("yes") or "resolved" in normalized or "fixed" in normalized:
            state.current_step = "completed"
            return self._reply(state, "Great, happy to help. Your charger should be ready to use now.", ["Start New Request"])
        state.current_step = "repair_choice"
        return self._reply(state, "No problem. Would you prefer in-house service or on-site service?", ["In-house Service", "On-site Service"])

    async def _repair_choice(self, state: SupportGraphState, normalized: str) -> ChatMessageResponse:
        state.service_type = "on_site" if "site" in normalized else "in_house"
        state.current_step = "awaiting_serial_number"
        return self._reply(state, "Please enter your charger serial number so I can validate the device.", [])

    async def _serial(self, state: SupportGraphState, message: str) -> ChatMessageResponse:
        serial = message.strip().upper()
        warranty = await self.tools.check_warranty(serial)
        if not warranty.valid:
            return self._reply(state, "This serial number is not available or seems incorrect. Please check and enter it again.", [])
        state.serial_number = warranty.serial_number
        state.warranty_active = warranty.warranty_active
        if state.route == "warranty" or state.current_step == "warranty":
            if state.warranty_action == "extended":
                state.current_step = "awaiting_extended_warranty_email"
                return self._reply(
                    state,
                    f"{warranty.message}\nProduct: {warranty.product_name}\nWarranty Expiry: {warranty.warranty_expiry}\nExtended warranty service is available for eligible chargers. Please share your email for the payment link and full details.",
                    [],
                )
            state.current_step = "completed"
            return self._reply(
                state,
                f"{warranty.message}\nProduct: {warranty.product_name}\nPurchase Date: {warranty.purchase_date}\nWarranty Expiry: {warranty.warranty_expiry}\nMemory policy: charger diagnostics are retained for 180 days for service quality.",
                ["Technical Support", "Warranty & Policy"],
            )
        state.current_step = "awaiting_city" if state.service_type == "on_site" else "awaiting_address"
        next_question = "Please select your city for technician visit." if state.service_type == "on_site" else "Please share pickup address for in-house service."
        options = ["Gurgaon", "Delhi", "Noida", "Chandigarh"] if state.service_type == "on_site" else []
        return self._reply(state, next_question, options)

    async def _city(self, state: SupportGraphState, city: str) -> ChatMessageResponse:
        available = {"gurgaon", "delhi", "noida", "chandigarh"}
        if city.lower() not in available:
            return self._reply(state, "Currently on-site service is available in Gurgaon, Delhi, Noida, and Chandigarh. Please choose one city.", ["Gurgaon", "Delhi", "Noida", "Chandigarh"])
        state.city = city.title()
        state.current_step = "awaiting_email"
        center = await self.tools.find_service_center(state.city)
        suffix = f" Nearest center: {center['name']}." if center else ""
        return self._reply(state, f"Your location is serviceable.{suffix} Please share your email for confirmation.", [])

    async def _create_ticket(self, state: SupportGraphState, email: str, background_tasks: BackgroundTasks | None) -> ChatMessageResponse:
        state.email = email.strip()
        payload = TicketCreate(
            session_id=state.session_id,
            serial_number=state.serial_number or "UNKNOWN",
            issue_type=state.issue_type or state.route or "general",
            service_type=state.service_type or "general",
            email=state.email,
            address=state.address,
            city=state.city,
            notes="Created by AI support workflow",
        )
        ticket = await self.tools.create_service_ticket(payload, background_tasks)
        state.current_step = "completed"
        location = state.city or "pickup address"
        return self._reply(state, f"Done. Ticket {ticket.ticket_id} is created for {location}. A confirmation email will be sent shortly.", ["Start New Request"])

    def _reply(self, state: SupportGraphState, response: str, options: list[str]) -> ChatMessageResponse:
        state.memory.append({"role": "assistant", "content": response})
        return ChatMessageResponse(
            session_id=state.session_id,
            response=response,
            current_step=state.current_step,
            options=options,
            state=state.model_dump(),
        )
