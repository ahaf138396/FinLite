from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.accounting import Account, JournalEntry, JournalLine
from app.models.payroll import Employee, PayrollRecord
from app.schemas.payroll import EmployeeCreate, PayrollRecordCreate
from app.utils.audit import record_audit


async def create_employee(session: AsyncSession, payload: EmployeeCreate):
    emp = Employee(**payload.dict())
    session.add(emp)
    await session.commit()
    await session.refresh(emp)
    return emp


async def generate_payroll(session: AsyncSession, payload: PayrollRecordCreate, user_id: int | None):
    employee = await session.get(Employee, payload.employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    gross = employee.base_salary + payload.overtime + payload.bonuses
    insurance = gross * (float(employee.insurance_rate) / 100)
    tax = gross * (float(employee.tax_rate) / 100)
    net = gross - insurance - tax - payload.deductions

    record = PayrollRecord(
        employee_id=payload.employee_id,
        month=payload.month,
        base_pay=employee.base_salary,
        overtime=payload.overtime,
        bonuses=payload.bonuses,
        deductions=payload.deductions + insurance + tax,
        net_pay=net,
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)

    await _post_payroll_entry(session, record, insurance, tax, user_id)
    await record_audit(session, user_id, "create", "payroll", f"Payroll {record.id} for employee {employee.full_name}")
    return record


async def _post_payroll_entry(session: AsyncSession, record: PayrollRecord, insurance: Decimal, tax: Decimal, user_id: int | None):
    salary_expense = await _get_account(session, "5100")
    tax_payable = await _get_account(session, "2401")
    insurance_payable = await _get_account(session, "2402")
    cash = await _get_account(session, "1000")

    entry = JournalEntry(description=f"Payroll {record.month}", fiscal_year_id=1, posted=True)
    session.add(entry)
    await session.flush()
    lines = [
        JournalLine(entry_id=entry.id, account_id=salary_expense.id, debit=record.net_pay + insurance + tax, credit=0),
        JournalLine(entry_id=entry.id, account_id=tax_payable.id, debit=0, credit=tax),
        JournalLine(entry_id=entry.id, account_id=insurance_payable.id, debit=0, credit=insurance),
        JournalLine(entry_id=entry.id, account_id=cash.id, debit=0, credit=record.net_pay),
    ]
    for line in lines:
        session.add(line)
    await session.commit()
    await record_audit(session, user_id, "post", "journal_entry", f"Payroll entry {entry.id}")


async def _get_account(session: AsyncSession, code: str) -> Account:
    result = await session.execute(select(Account).where(Account.code == code))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=400, detail=f"Account {code} missing")
    return account
