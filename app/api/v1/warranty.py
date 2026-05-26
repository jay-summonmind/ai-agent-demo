from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.warranty import WarrantyResponse
from app.services.warranty.service import WarrantyService

router = APIRouter()
service = WarrantyService()


@router.get("/{serial_number}", response_model=WarrantyResponse)
async def get_warranty(serial_number: str) -> WarrantyResponse:
    warranty = await service.check_warranty(serial_number)
    if not warranty.valid:
        raise HTTPException(status_code=404, detail=warranty.message)
    return warranty
