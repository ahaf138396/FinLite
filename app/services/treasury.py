from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.treasury import BankAccount, Cheque, Payment
from app.schemas.treasury import BankAccountCreate, ChequeCreate, PaymentCreate
from app.utils.audit import record_audit


async def create_bank_account(session: AsyncSession, payload: BankAccountCreate):
    bank = BankAccount(**payload.dict())
    session.add(bank)
    await session.commit()
    await session.refresh(bank)
    return bank


async def issue_cheque(session: AsyncSession, payload: ChequeCreate):
    bank = await session.get(BankAccount, payload.bank_account_id)
    if not bank:
        raise HTTPException(status_code=404, detail="Bank account not found")
    cheque = Cheque(number=payload.number, amount=payload.amount, bank_account_id=payload.bank_account_id)
    session.add(cheque)
    await session.commit()
    await session.refresh(cheque)
    return cheque


async def record_payment(session: AsyncSession, payload: PaymentCreate, user_id: int | None):
    payment = Payment(**payload.dict())
    if payment.bank_account_id:
        bank = await session.get(BankAccount, payment.bank_account_id)
        if not bank:
            raise HTTPException(status_code=404, detail="Bank account not found")
        bank.balance = bank.balance + payment.amount if payment.method in ["bank", "cash"] else bank.balance
    if payment.cheque_id:
        cheque = await session.get(Cheque, payment.cheque_id)
        if not cheque:
            raise HTTPException(status_code=404, detail="Cheque not found")
        cheque.status = "cleared" if payload.method == "cheque" else cheque.status
    session.add(payment)
    await session.commit()
    await session.refresh(payment)
    await record_audit(session, user_id, "create", "payment", f"Payment {payment.id} recorded")
    return payment


async def update_cheque_status(session: AsyncSession, cheque_id: int, status: str):
    cheque = await session.get(Cheque, cheque_id)
    if not cheque:
        raise HTTPException(status_code=404, detail="Cheque not found")
    cheque.status = status
    await session.commit()
    return cheque
