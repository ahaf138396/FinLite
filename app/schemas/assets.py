from pydantic import BaseModel, ConfigDict


class AssetCreate(BaseModel):
    name: str
    category: str | None = None
    cost: float
    useful_life_months: int
    salvage_value: float = 0


class AssetRead(AssetCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class DepreciationScheduleRead(BaseModel):
    id: int
    asset_id: int
    period: str
    amount: float
    posted: str

    model_config = ConfigDict(from_attributes=True)
