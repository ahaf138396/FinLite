from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.models.accounting import Account, JournalEntry, JournalLine
from app.models.sales import Customer, Invoice, InvoiceLine
from app.schemas.sales import CustomerCreate, InvoiceCreate
from app.utils.audit import record_audit


async def create_customer(session: AsyncSession, payload: CustomerCreate):
    customer = Customer(**payload.dict())
    session.add(customer)
    await session.commit()
    await session.refresh(customer)
    return customer


def _calculate_invoice_totals(payload: InvoiceCreate):
    subtotal = sum([(line.unit_price * line.quantity) - line.discount for line in payload.lines])
    vat_total = sum([(line.unit_price * line.quantity - line.discount) * (line.vat_percent or settings.default_vat_percent) / 100 for line in payload.lines])
    total = subtotal + vat_total - payload.discount
    return subtotal, vat_total, total


async def create_invoice(session: AsyncSession, payload: InvoiceCreate, user_id: int | None):
    subtotal, vat_total, total = _calculate_invoice_totals(payload)
    invoice = Invoice(
        customer_id=payload.customer_id,
        supplier_id=payload.supplier_id,
        number=payload.number,
        type=payload.type,
        discount=payload.discount,
        total=total,
        vat_amount=vat_total,
        status="posted",
    )
    session.add(invoice)
    await session.flush()
    for line in payload.lines:
        item = InvoiceLine(
            invoice_id=invoice.id,
            product_id=line.product_id,
            description=line.description,
            quantity=line.quantity,
            unit_price=line.unit_price,
            vat_percent=line.vat_percent,
            discount=line.discount,
        )
        session.add(item)
    await session.commit()
    await session.refresh(invoice)

    # Generate accounting entry for sales or purchase
    await _post_invoice_entry(session, invoice, subtotal, vat_total, user_id)
    await record_audit(session, user_id, "create", "invoice", f"Invoice {invoice.number} {invoice.type}")
    return invoice


async def _post_invoice_entry(session: AsyncSession, invoice: Invoice, subtotal: Decimal, vat_total: Decimal, user_id: int | None):
    receivable_account = await _get_account_by_code(session, "1100")
    revenue_account = await _get_account_by_code(session, "4100")
    vat_payable = await _get_account_by_code(session, "2400")

    entry = JournalEntry(description=f"Invoice {invoice.number}", fiscal_year_id=1, posted=True)
    session.add(entry)
    await session.flush()

    lines = [
        JournalLine(entry_id=entry.id, account_id=receivable_account.id, debit=invoice.total, credit=0),
        JournalLine(entry_id=entry.id, account_id=revenue_account.id, debit=0, credit=subtotal),
        JournalLine(entry_id=entry.id, account_id=vat_payable.id, debit=0, credit=vat_total),
    ]
    for ln in lines:
        session.add(ln)
    await session.commit()
    await record_audit(session, user_id, "post", "journal_entry", f"Invoice entry {entry.id}")


async def _get_account_by_code(session: AsyncSession, code: str) -> Account:
    result = await session.execute(select(Account).where(Account.code == code))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=400, detail=f"Account {code} missing")
    return account
