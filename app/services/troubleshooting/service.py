from __future__ import annotations

from app.services.storage.json_store import JsonStore


class TroubleshootingService:
    def __init__(self) -> None:
        self.store = JsonStore("troubleshooting.json")

    async def classify_issue(self, text: str) -> str:
        normalized = text.lower()
        if "slow" in normalized:
            return "slow_charging"
        if "damage" in normalized or "broken" in normalized:
            return "physically_damaged"
        if "fan" in normalized or "noise" in normalized:
            return "fan_issue"
        if "not charging" in normalized or "no charging" in normalized:
            return "no_charging"
        if "not working" in normalized:
            return "charger_not_working"
        return "general"

    async def fetch_steps(self, issue_type: str) -> list[str]:
        rows = await self.store.read()
        match = next((row for row in rows if row["issue_type"] == issue_type), None)
        if match:
            return match["steps"]
        return [
            "Check that the charger is connected to a stable power source.",
            "Inspect the cable and connector for visible damage.",
            "Restart the charger and try again after two minutes.",
        ]
