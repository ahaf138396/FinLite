from datetime import datetime
from pydantic import BaseModel


class SystemSettingCreate(BaseModel):
    key: str
    value: str


class SystemSettingRead(SystemSettingCreate):
    id: int

    class Config:
        orm_mode = True


class AuditLogRead(BaseModel):
    id: int
    user_id: int | None
    action: str
    entity: str
    timestamp: datetime
    details: str | None = None

    class Config:
        orm_mode = True
