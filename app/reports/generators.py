from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.accounting import Account, JournalLine, JournalEntry
from app.models.sales import Invoice


async def trial_balance(session: AsyncSession):
    query = (
        select(
            Account.code,
            Account.name,
            func.sum(JournalLine.debit).label("debit"),
            func.sum(JournalLine.credit).label("credit"),
        )
        .join(JournalLine.account)
        .join(JournalLine.entry)
        .group_by(Account.id)
    )
    result = await session.execute(query)
    return [dict(r) for r in result]


async def ledger(session: AsyncSession, account_id: int):
    query = (
        select(JournalEntry.date, JournalEntry.description, JournalLine.debit, JournalLine.credit)
        .join(JournalLine.entry)
        .where(JournalLine.account_id == account_id)
    )
    result = await session.execute(query.order_by(JournalEntry.date))
    return [dict(r) for r in result]


async def vat_report(session: AsyncSession, quarter: int):
    query = select(Invoice.number, Invoice.date, Invoice.total, Invoice.vat_amount).where(Invoice.type == "sales")
    result = await session.execute(query)
    return [dict(r) for r in result]
