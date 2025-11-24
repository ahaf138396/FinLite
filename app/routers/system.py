import json
from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.auth import require_role
from app.db.session import get_session
from app.models.system import SystemSetting, AuditLog
from app.schemas.system import SystemSettingCreate, SystemSettingRead, AuditLogRead

router = APIRouter(prefix="/system", tags=["System"])


@router.get("/health")
async def health_check():
    return {"status": "ok"}


@router.post("/settings", response_model=SystemSettingRead, dependencies=[Depends(require_role("admin"))])
async def set_setting(payload: SystemSettingCreate, session: AsyncSession = Depends(get_session)):
    setting = SystemSetting(**payload.dict())
    session.add(setting)
    await session.commit()
    await session.refresh(setting)
    return setting


@router.get("/audit", response_model=list[AuditLogRead])
async def audit_logs(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(100))
    return result.scalars().all()


@router.get("/backup", dependencies=[Depends(require_role("admin"))])
async def backup(session: AsyncSession = Depends(get_session)):
    data = {}
    for model in [SystemSetting, AuditLog]:
        result = await session.execute(select(model))
        data[model.__tablename__] = [row.__dict__ for row in result.scalars().all()]
    path = "backup.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, default=str)
    return {"file": path}


@router.post("/restore", dependencies=[Depends(require_role("admin"))])
async def restore(file: UploadFile, session: AsyncSession = Depends(get_session)):
    contents = await file.read()
    data = json.loads(contents)
    for model in [SystemSetting, AuditLog]:
        entries = data.get(model.__tablename__, [])
        for entry in entries:
            entry.pop("_sa_instance_state", None)
            obj = model(**entry)
            session.add(obj)
    await session.commit()
    return {"status": "restored"}
