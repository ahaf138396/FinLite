from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, field_validator


class FiscalYearCreate(BaseModel):
    name: str
    start_date: datetime
    end_date: datetime


class FiscalYearRead(FiscalYearCreate):
    id: int
    closed: bool

    model_config = ConfigDict(from_attributes=True)


class AccountBase(BaseModel):
    code: str
    name: str
    type: str
    parent_id: Optional[int] = None


class AccountCreate(AccountBase):
    pass


class AccountRead(AccountBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class JournalLineBase(BaseModel):
    account_id: int
    debit: float = 0
    credit: float = 0
    description: Optional[str] = None


class JournalEntryCreate(BaseModel):
    description: str
    date: datetime
    fiscal_year_id: int
    lines: List[JournalLineBase]

    @field_validator("lines")
    @classmethod
    def ensure_balanced(cls, v: List[JournalLineBase]):
        debit = sum(line.debit for line in v)
        credit = sum(line.credit for line in v)
        if round(debit, 2) != round(credit, 2):
            raise ValueError("Journal entry not balanced")
        return v


class JournalLineRead(JournalLineBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class JournalEntryRead(BaseModel):
    id: int
    description: str
    date: datetime
    fiscal_year_id: int
    lines: List[JournalLineRead]

    model_config = ConfigDict(from_attributes=True)
