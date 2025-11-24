from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.db.session import get_session
from app.schemas.purchases import ExpenseCategoryCreate, ExpenseCategoryRead, SupplierCreate, SupplierRead
from app.services import purchases as purchases_service

router = APIRouter(prefix="/purchases", tags=["Purchases"])


@router.post("/suppliers", response_model=SupplierRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_supplier(payload: SupplierCreate, session: AsyncSession = Depends(get_session)):
    return await purchases_service.create_supplier(session, payload)


@router.post("/expense-categories", response_model=ExpenseCategoryRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_category(payload: ExpenseCategoryCreate, session: AsyncSession = Depends(get_session)):
    return await purchases_service.create_expense_category(session, payload)
