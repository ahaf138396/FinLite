from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, Numeric, String

from app.db.base_class import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True)
    full_name = Column(String, nullable=False)
    national_id = Column(String, unique=True, nullable=False)
    base_salary = Column(Numeric(18, 2), default=0)
    insurance_rate = Column(Numeric(5, 2), default=7)
    tax_rate = Column(Numeric(5, 2), default=10)


class PayrollRecord(Base):
    __tablename__ = "payroll_records"

    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, nullable=False)
    month = Column(String, nullable=False)
    base_pay = Column(Numeric(18, 2), default=0)
    overtime = Column(Numeric(18, 2), default=0)
    bonuses = Column(Numeric(18, 2), default=0)
    deductions = Column(Numeric(18, 2), default=0)
    net_pay = Column(Numeric(18, 2), default=0)
    generated_at = Column(DateTime, default=datetime.utcnow)
