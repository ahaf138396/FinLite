from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.inventory import Product, Warehouse, StockMovement
from app.schemas.inventory import ProductCreate, WarehouseCreate, StockMovementCreate


async def create_product(session: AsyncSession, payload: ProductCreate):
    product = Product(**payload.dict())
    session.add(product)
    await session.commit()
    await session.refresh(product)
    return product


async def create_warehouse(session: AsyncSession, payload: WarehouseCreate):
    warehouse = Warehouse(**payload.dict())
    session.add(warehouse)
    await session.commit()
    await session.refresh(warehouse)
    return warehouse


async def record_stock_movement(session: AsyncSession, payload: StockMovementCreate):
    product = await session.get(Product, payload.product_id)
    warehouse = await session.get(Warehouse, payload.warehouse_id)
    if not product or not warehouse:
        raise HTTPException(status_code=404, detail="Product or warehouse missing")
    movement = StockMovement(**payload.dict())
    session.add(movement)
    await session.commit()
    await session.refresh(movement)
    return movement


async def get_stock_level(session: AsyncSession, product_id: int, warehouse_id: int | None = None) -> float:
    query = select(func.sum(StockMovement.quantity)).where(StockMovement.product_id == product_id)
    if warehouse_id:
        query = query.where(StockMovement.warehouse_id == warehouse_id)
    result = await session.execute(query)
    qty = result.scalar_one_or_none() or 0
    return float(qty)
