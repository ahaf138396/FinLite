from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class BankAccount(Base):
    __tablename__ = "bank_accounts"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    iban = Column(String, nullable=False, unique=True)
    balance = Column(Numeric(18, 2), default=0)

    payments = relationship("Payment", back_populates="bank_account")


class Cheque(Base):
    __tablename__ = "cheques"

    id = Column(Integer, primary_key=True)
    number = Column(String, unique=True, nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
    issue_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="issued")
    bank_account_id = Column(Integer, ForeignKey("bank_accounts.id"))

    bank_account = relationship("BankAccount")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True)
    amount = Column(Numeric(18, 2), nullable=False)
    method = Column(String, nullable=False)  # cash, bank, cheque
    reference = Column(String, nullable=True)
    bank_account_id = Column(Integer, ForeignKey("bank_accounts.id"), nullable=True)
    cheque_id = Column(Integer, ForeignKey("cheques.id"), nullable=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    cleared = Column(Boolean, default=False)

    bank_account = relationship("BankAccount", back_populates="payments")
    cheque = relationship("Cheque")
    invoice = relationship("Invoice", back_populates="payments")
