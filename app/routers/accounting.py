from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.db.session import get_session
from app.schemas.accounting import AccountCreate, AccountRead, FiscalYearCreate, FiscalYearRead, JournalEntryCreate, JournalEntryRead
from app.services import accounting as accounting_service

router = APIRouter(prefix="/accounting", tags=["Accounting"])


@router.post("/fiscal-years", response_model=FiscalYearRead, dependencies=[Depends(require_role("admin"))])
async def create_fiscal_year(payload: FiscalYearCreate, session: AsyncSession = Depends(get_session)):
    return await accounting_service.create_fiscal_year(session, payload)


@router.post("/fiscal-years/{fy_id}/close", response_model=FiscalYearRead, dependencies=[Depends(require_role("admin"))])
async def close_fiscal_year(fy_id: int, session: AsyncSession = Depends(get_session)):
    return await accounting_service.close_fiscal_year(session, fy_id)


@router.post("/accounts", response_model=AccountRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_account(payload: AccountCreate, session: AsyncSession = Depends(get_session)):
    return await accounting_service.create_account(session, payload)


@router.delete("/accounts/{account_id}", dependencies=[Depends(require_role("admin"))])
async def delete_account(account_id: int, session: AsyncSession = Depends(get_session)):
    await accounting_service.delete_account(session, account_id)
    return {"status": "deleted"}


@router.post("/journal-entries", response_model=JournalEntryRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_journal_entry(payload: JournalEntryCreate, session: AsyncSession = Depends(get_session)):
    entry = await accounting_service.create_journal_entry(session, payload, None)
    return entry
