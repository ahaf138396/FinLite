from datetime import datetime, timedelta
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.accounting import Account, JournalEntry, JournalLine
from app.models.assets import Asset, DepreciationSchedule
from app.schemas.assets import AssetCreate
from app.utils.audit import record_audit


async def register_asset(session: AsyncSession, payload: AssetCreate, user_id: int | None):
    asset = Asset(**payload.dict())
    session.add(asset)
    await session.commit()
    await session.refresh(asset)
    await _build_depreciation_schedule(session, asset)
    await record_audit(session, user_id, "create", "asset", f"Asset {asset.name}")
    return asset


async def _build_depreciation_schedule(session: AsyncSession, asset: Asset):
    monthly_amount = float((asset.cost - asset.salvage_value) / asset.useful_life_months)
    schedules = []
    for i in range(asset.useful_life_months):
        period = (datetime.utcnow() + timedelta(days=30 * i)).strftime("%Y-%m")
        schedules.append(DepreciationSchedule(asset_id=asset.id, period=period, amount=monthly_amount))
    session.add_all(schedules)
    await session.commit()


async def post_depreciation(session: AsyncSession, schedule_id: int, user_id: int | None):
    schedule = await session.get(DepreciationSchedule, schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    if schedule.posted == "posted":
        return schedule
    asset = await session.get(Asset, schedule.asset_id)
    dep_expense = await _get_account(session, "5200")
    acc_dep = await _get_account(session, "1700")

    entry = JournalEntry(description=f"Depreciation {schedule.period}", fiscal_year_id=1, posted=True)
    session.add(entry)
    await session.flush()

    session.add_all(
        [
            JournalLine(entry_id=entry.id, account_id=dep_expense.id, debit=schedule.amount, credit=0),
            JournalLine(entry_id=entry.id, account_id=acc_dep.id, debit=0, credit=schedule.amount),
        ]
    )
    schedule.posted = "posted"
    await session.commit()
    await record_audit(session, user_id, "post", "depreciation", f"Schedule {schedule.id} posted for asset {asset.name}")
    return schedule


async def _get_account(session: AsyncSession, code: str) -> Account:
    result = await session.execute(select(Account).where(Account.code == code))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=400, detail=f"Account {code} missing")
    return account
