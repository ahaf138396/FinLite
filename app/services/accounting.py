from datetime import datetime
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.accounting import Account, FiscalYear, JournalEntry, JournalLine
from app.schemas.accounting import AccountCreate, FiscalYearCreate, JournalEntryCreate
from app.utils.audit import record_audit


async def create_fiscal_year(session: AsyncSession, payload: FiscalYearCreate):
    fy = FiscalYear(**payload.dict())
    session.add(fy)
    await session.commit()
    await session.refresh(fy)
    await record_audit(session, None, "create", "fiscal_year", f"Created {fy.name}")
    return fy


async def close_fiscal_year(session: AsyncSession, fy_id: int):
    fy = await session.get(FiscalYear, fy_id)
    if not fy:
        raise HTTPException(status_code=404, detail="Fiscal year not found")
    fy.closed = True
    await session.commit()
    await record_audit(session, None, "close", "fiscal_year", f"Closed {fy.name}")
    return fy


async def create_account(session: AsyncSession, payload: AccountCreate):
    account = Account(**payload.dict())
    session.add(account)
    await session.commit()
    await session.refresh(account)
    await record_audit(session, None, "create", "account", f"Created {account.code}")
    return account


async def delete_account(session: AsyncSession, account_id: int):
    account = await session.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    usage = await session.execute(select(func.count()).select_from(JournalLine).where(JournalLine.account_id == account_id))
    if usage.scalar_one() > 0:
        raise HTTPException(status_code=400, detail="Account used in journal entries")
    await session.delete(account)
    await session.commit()
    await record_audit(session, None, "delete", "account", f"Deleted {account.code}")


async def create_journal_entry(session: AsyncSession, payload: JournalEntryCreate, user_id: int | None):
    fiscal_year = await session.get(FiscalYear, payload.fiscal_year_id)
    if not fiscal_year or fiscal_year.closed:
        raise HTTPException(status_code=400, detail="Fiscal year closed or missing")

    debit = sum([line.debit for line in payload.lines])
    credit = sum([line.credit for line in payload.lines])
    if round(debit, 2) != round(credit, 2):
        raise HTTPException(status_code=400, detail="Entry not balanced")

    entry = JournalEntry(description=payload.description, date=payload.date, fiscal_year_id=payload.fiscal_year_id, posted=True)
    session.add(entry)
    await session.flush()
    for line in payload.lines:
        jl = JournalLine(entry_id=entry.id, account_id=line.account_id, debit=line.debit, credit=line.credit, description=line.description)
        session.add(jl)
    await session.commit()
    await session.refresh(entry)
    await record_audit(session, user_id, "create", "journal_entry", f"Entry {entry.id} posted")
    return entry


async def generate_opening_entry(session: AsyncSession, fy_id: int):
    fy = await session.get(FiscalYear, fy_id)
    if not fy:
        raise HTTPException(status_code=404, detail="Fiscal year not found")
    previous_entries = await session.execute(select(JournalLine.account_id, func.sum(JournalLine.debit - JournalLine.credit)).join(JournalEntry).where(JournalEntry.fiscal_year_id == fy_id).group_by(JournalLine.account_id))
    lines = []
    for account_id, balance in previous_entries.all():
        if balance > 0:
            lines.append({"account_id": account_id, "debit": float(balance), "credit": 0})
        elif balance < 0:
            lines.append({"account_id": account_id, "debit": 0, "credit": float(abs(balance))})
    payload = JournalEntryCreate(description="Opening Entry", date=datetime.utcnow(), fiscal_year_id=fy_id, lines=lines)
    return await create_journal_entry(session, payload, None)
