from __future__ import annotations

from datetime import date
from pydantic import BaseModel


class WarrantyResponse(BaseModel):
    valid: bool
    serial_number: str
    product_name: str | None = None
    purchase_date: date | None = None
    warranty_expiry: date | None = None
    warranty_active: bool = False
    message: str
