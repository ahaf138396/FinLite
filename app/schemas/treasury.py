from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class BankAccountCreate(BaseModel):
    name: str
    iban: str


class BankAccountRead(BankAccountCreate):
    id: int
    balance: float

    class Config:
        orm_mode = True


class ChequeCreate(BaseModel):
    number: str
    amount: float
    bank_account_id: int


class PaymentCreate(BaseModel):
    amount: float
    method: str
    reference: Optional[str] = None
    bank_account_id: Optional[int] = None
    cheque_id: Optional[int] = None
    invoice_id: Optional[int] = None


class PaymentRead(PaymentCreate):
    id: int
    created_at: datetime
    cleared: bool

    class Config:
        orm_mode = True
