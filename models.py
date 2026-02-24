from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum
from database import Base


class OrderStatus(str, enum.Enum):
    """Статуси замовлення"""
    CREATED = "created"
    COMPLETED = "completed"
    PAID = "paid"


class Product(Base):
    """Модель продукту"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    price = Column(Float, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)

    orders = relationship("Order", back_populates="product")


class Order(Base):
    """Модель замовлення"""
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.CREATED, nullable=False)
    discount = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)

    product = relationship("Product", back_populates="orders")
    invoice = relationship("Invoice", back_populates="order", uselist=False)


class Invoice(Base):
    """Модель рахунку"""
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, unique=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)

    order = relationship("Order", back_populates="invoice")

