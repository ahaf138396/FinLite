from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=True)
    purchase_date = Column(DateTime, default=datetime.utcnow)
    cost = Column(Numeric(18, 2), nullable=False)
    useful_life_months = Column(Integer, nullable=False)
    salvage_value = Column(Numeric(18, 2), default=0)

    schedules = relationship("DepreciationSchedule", back_populates="asset", cascade="all, delete-orphan")


class DepreciationSchedule(Base):
    __tablename__ = "depreciation_schedules"

    id = Column(Integer, primary_key=True)
    asset_id = Column(Integer, ForeignKey("assets.id"))
    period = Column(String, nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
    posted = Column(String, default="pending")

    asset = relationship("Asset", back_populates="schedules")
