from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(32), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Product(Base):
    __tablename__ = "products"

    product_id = Column(String(32), primary_key=True)
    name = Column(String(128), nullable=False)
    category = Column(String(32))
    price = Column(Numeric(10, 2))
    stock = Column(Integer)
    description = Column(Text)
    specs = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(String(32), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String(32))
    items = Column(JSONB)
    total = Column(Numeric(10, 2))
    created_at = Column(DateTime)
    shipped_at = Column(DateTime)
    tracking_number = Column(String(64))
    carrier = Column(String(32))
    estimated_delivery = Column(String(16))
    delivered_at = Column(DateTime)
    refund_reason = Column(String(256))
    refund_status = Column(String(32))
    refund_requested_at = Column(DateTime)


class Logistics(Base):
    __tablename__ = "logistics"

    tracking_number = Column(String(64), primary_key=True)
    carrier = Column(String(32))
    status = Column(String(32))
    events = Column(JSONB)
