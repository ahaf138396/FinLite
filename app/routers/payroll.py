from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.db.session import get_session
from app.schemas.payroll import EmployeeCreate, EmployeeRead, PayrollRecordCreate, PayrollRecordRead
from app.services import payroll as payroll_service

router = APIRouter(prefix="/payroll", tags=["Payroll"])


@router.post("/employees", response_model=EmployeeRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_employee(payload: EmployeeCreate, session: AsyncSession = Depends(get_session)):
    return await payroll_service.create_employee(session, payload)


@router.post("/runs", response_model=PayrollRecordRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def run_payroll(payload: PayrollRecordCreate, session: AsyncSession = Depends(get_session)):
    return await payroll_service.generate_payroll(session, payload, None)
