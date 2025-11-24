from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class CustomerCreate(BaseModel):
    name: str
    tax_id: Optional[str] = None
    contact: Optional[str] = None


class CustomerRead(CustomerCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class InvoiceLineCreate(BaseModel):
    description: str
    quantity: int
    unit_price: float
    vat_percent: float = 0
    discount: float = 0
    product_id: Optional[int] = None


class InvoiceCreate(BaseModel):
    customer_id: Optional[int] = None
    supplier_id: Optional[int] = None
    number: str
    type: str  # sales or purchase
    discount: float = 0
    lines: List[InvoiceLineCreate]


class InvoiceRead(BaseModel):
    id: int
    number: str
    date: datetime
    type: str
    status: str
    total: float
    vat_amount: float
    discount: float
    lines: List[InvoiceLineCreate]

    model_config = ConfigDict(from_attributes=True)
