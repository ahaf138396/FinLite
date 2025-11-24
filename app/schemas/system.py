from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SystemSettingCreate(BaseModel):
    key: str
    value: str


class SystemSettingRead(SystemSettingCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class AuditLogRead(BaseModel):
    id: int
    user_id: int | None
    action: str
    entity: str
    timestamp: datetime
    details: str | None = None

    model_config = ConfigDict(from_attributes=True)
