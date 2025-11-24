from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.db.session import get_session
from app.reports import generators

router = APIRouter(prefix="/reports", tags=["Reports"], dependencies=[Depends(require_role("viewer", "accountant", "admin"))])


@router.get("/trial-balance")
async def trial_balance(session: AsyncSession = Depends(get_session)):
    return await generators.trial_balance(session)


@router.get("/ledger/{account_id}")
async def ledger(account_id: int, session: AsyncSession = Depends(get_session)):
    return await generators.ledger(session, account_id)


@router.get("/vat/{quarter}")
async def vat_report(quarter: int, session: AsyncSession = Depends(get_session)):
    return await generators.vat_report(session, quarter)
