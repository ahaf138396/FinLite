from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.db.session import get_session
from app.schemas.assets import AssetCreate, AssetRead, DepreciationScheduleRead
from app.services import assets as assets_service

router = APIRouter(prefix="/assets", tags=["Fixed Assets"])


@router.post("/register", response_model=AssetRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def register_asset(payload: AssetCreate, session: AsyncSession = Depends(get_session)):
    return await assets_service.register_asset(session, payload, None)


@router.post("/depreciation/{schedule_id}", response_model=DepreciationScheduleRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def post_depreciation(schedule_id: int, session: AsyncSession = Depends(get_session)):
    return await assets_service.post_depreciation(session, schedule_id, None)
