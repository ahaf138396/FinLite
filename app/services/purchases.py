from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.purchases import Supplier, ExpenseCategory
from app.schemas.purchases import SupplierCreate, ExpenseCategoryCreate


async def create_supplier(session: AsyncSession, payload: SupplierCreate):
    supplier = Supplier(**payload.dict())
    session.add(supplier)
    await session.commit()
    await session.refresh(supplier)
    return supplier


async def create_expense_category(session: AsyncSession, payload: ExpenseCategoryCreate):
    category = ExpenseCategory(**payload.dict())
    session.add(category)
    await session.commit()
    await session.refresh(category)
    return category


async def get_supplier(session: AsyncSession, supplier_id: int) -> Supplier:
    supplier = await session.get(Supplier, supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return supplier
