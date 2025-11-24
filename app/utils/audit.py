from sqlalchemy.ext.asyncio import AsyncSession
from app.models.system import AuditLog


async def record_audit(session: AsyncSession, user_id: int | None, action: str, entity: str, details: str | None = None) -> None:
    log = AuditLog(user_id=user_id, action=action, entity=entity, details=details)
    session.add(log)
    await session.commit()
