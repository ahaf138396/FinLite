from datetime import datetime
from pydantic import BaseModel


class EmployeeCreate(BaseModel):
    full_name: str
    national_id: str
    base_salary: float
    insurance_rate: float = 7
    tax_rate: float = 10


class EmployeeRead(EmployeeCreate):
    id: int

    class Config:
        orm_mode = True


class PayrollRecordCreate(BaseModel):
    employee_id: int
    month: str
    overtime: float = 0
    bonuses: float = 0
    deductions: float = 0


class PayrollRecordRead(BaseModel):
    id: int
    employee_id: int
    month: str
    base_pay: float
    overtime: float
    bonuses: float
    deductions: float
    net_pay: float
    generated_at: datetime

    class Config:
        orm_mode = True
