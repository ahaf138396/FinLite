from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ProductCreate(BaseModel):
    name: str
    category: str | None = None
    sku: str | None = None
    price: float = 0


class ProductRead(ProductCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class WarehouseCreate(BaseModel):
    name: str
    location: str | None = None


class WarehouseRead(WarehouseCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class StockMovementCreate(BaseModel):
    product_id: int
    warehouse_id: int
    quantity: int
    direction: str
    reference: str | None = None


class StockMovementRead(StockMovementCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
