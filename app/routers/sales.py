from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.db.session import get_session
from app.schemas.sales import CustomerCreate, CustomerRead, InvoiceCreate, InvoiceRead
from app.services import sales as sales_service

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.post("/customers", response_model=CustomerRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_customer(payload: CustomerCreate, session: AsyncSession = Depends(get_session)):
    return await sales_service.create_customer(session, payload)


@router.post("/invoices", response_model=InvoiceRead, dependencies=[Depends(require_role("accountant", "admin"))])
async def create_invoice(payload: InvoiceCreate, session: AsyncSession = Depends(get_session)):
    invoice = await sales_service.create_invoice(session, payload, None)
    return invoice


@router.post("/tax/submit")
async def submit_tax(invoice_id: int):
    # Mocked integration to سامانه مودیان but returns realistic response
    return {"invoice_id": invoice_id, "status": "submitted", "authority": "سامانه مودیان"}
