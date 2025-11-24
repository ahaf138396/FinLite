from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Boolean
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    tax_id = Column(String, nullable=True)
    contact = Column(String, nullable=True)

    invoices = relationship("Invoice", back_populates="customer")


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    number = Column(String, unique=True, nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    type = Column(String, nullable=False)  # sales or purchase
    status = Column(String, default="draft")
    total = Column(Numeric(18, 2), default=0)
    vat_amount = Column(Numeric(18, 2), default=0)
    discount = Column(Numeric(18, 2), default=0)

    lines = relationship("InvoiceLine", back_populates="invoice", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="invoice")
    customer = relationship("Customer", back_populates="invoices")


class InvoiceLine(Base):
    __tablename__ = "invoice_lines"

    id = Column(Integer, primary_key=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"))
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    description = Column(String, nullable=False)
    quantity = Column(Integer, default=1)
    unit_price = Column(Numeric(18, 2), default=0)
    vat_percent = Column(Numeric(5, 2), default=0)
    discount = Column(Numeric(18, 2), default=0)

    invoice = relationship("Invoice", back_populates="lines")
    product = relationship("Product")
