from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.db.session import get_session
from app.schemas.treasury import BankAccountCreate, BankAccountRead, ChequeCreate, PaymentCreate, PaymentRead
from app.services import treasury as treasury_service

router = APIRouter(prefix="/treasury", tags=["Treasury"])


@router.post("/banks", response_model=BankAccountRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_bank(payload: BankAccountCreate, session: AsyncSession = Depends(get_session)):
    return await treasury_service.create_bank_account(session, payload)


@router.post("/cheques", dependencies=[Depends(require_role("accountant", "admin"))])
async def issue_cheque(payload: ChequeCreate, session: AsyncSession = Depends(get_session)):
    return await treasury_service.issue_cheque(session, payload)


@router.post("/payments", response_model=PaymentRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def record_payment(payload: PaymentCreate, session: AsyncSession = Depends(get_session)):
    payment = await treasury_service.record_payment(session, payload, None)
    return payment


@router.post("/cheques/{cheque_id}/status", dependencies=[Depends(require_role("accountant", "admin"))])
async def update_cheque(cheque_id: int, status: str, session: AsyncSession = Depends(get_session)):
    return await treasury_service.update_cheque_status(session, cheque_id, status)
