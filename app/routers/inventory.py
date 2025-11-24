from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.db.session import get_session
from app.schemas.inventory import ProductCreate, ProductRead, StockMovementCreate, StockMovementRead, WarehouseCreate, WarehouseRead
from app.services import inventory as inventory_service

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.post("/products", response_model=ProductRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_product(payload: ProductCreate, session: AsyncSession = Depends(get_session)):
    return await inventory_service.create_product(session, payload)


@router.post("/warehouses", response_model=WarehouseRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_warehouse(payload: WarehouseCreate, session: AsyncSession = Depends(get_session)):
    return await inventory_service.create_warehouse(session, payload)


@router.post("/movements", response_model=StockMovementRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def record_movement(payload: StockMovementCreate, session: AsyncSession = Depends(get_session)):
    return await inventory_service.record_stock_movement(session, payload)


@router.get("/products/{product_id}/stock")
async def stock_level(product_id: int, warehouse_id: int | None = None, session: AsyncSession = Depends(get_session)):
    qty = await inventory_service.get_stock_level(session, product_id, warehouse_id)
    return {"product_id": product_id, "warehouse_id": warehouse_id, "quantity": qty}
