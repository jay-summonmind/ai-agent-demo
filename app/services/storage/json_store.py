from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import aiofiles

from app.core.config import settings


class JsonStore:
    def __init__(self, file_name: str):
        self.path = Path(settings.data_dir) / file_name

    async def read(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        async with aiofiles.open(self.path, "r", encoding="utf-8") as file:
            content = await file.read()
        return json.loads(content or "[]")

    async def write(self, rows: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        async with aiofiles.open(self.path, "w", encoding="utf-8") as file:
            await file.write(json.dumps(rows, indent=2, default=str))

    async def append(self, row: dict[str, Any]) -> None:
        rows = await self.read()
        rows.append(row)
        await self.write(rows)
