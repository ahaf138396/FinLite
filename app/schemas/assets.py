from pydantic import BaseModel


class AssetCreate(BaseModel):
    name: str
    category: str | None = None
    cost: float
    useful_life_months: int
    salvage_value: float = 0


class AssetRead(AssetCreate):
    id: int

    class Config:
        orm_mode = True


class DepreciationScheduleRead(BaseModel):
    id: int
    asset_id: int
    period: str
    amount: float
    posted: str

    class Config:
        orm_mode = True
