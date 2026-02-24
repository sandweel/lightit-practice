from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from models import OrderStatus


class ProductBase(BaseModel):
    """Базова схема продукту"""
    name: str = Field(..., min_length=1, max_length=255)
    price: float = Field(..., gt=0)


class ProductCreate(ProductBase):
    """Схема для створення продукту"""
    pass


class ProductResponse(ProductBase):
    """Схема відповіді з продуктом"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    """Базова схема замовлення"""
    product_id: int


class OrderCreate(OrderBase):
    """Схема для створення замовлення"""
    pass


class OrderResponse(BaseModel):
    """Схема відповіді з замовленням"""
    id: int
    product_id: int
    status: OrderStatus
    discount: float
    created_at: datetime
    product: ProductResponse
    
    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    """Схема для списку замовлень"""
    id: int
    product_id: int
    status: OrderStatus
    discount: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class InvoiceResponse(BaseModel):
    """Схема відповіді з рахунком"""
    id: int
    order_id: int
    created_at: datetime
    order: OrderResponse
    
    class Config:
        from_attributes = True


class InvoiceDetailResponse(BaseModel):
    """Детальна інформація про рахунок"""
    invoice_id: int
    invoice_date: datetime
    order_date: datetime
    product_name: str
    product_price: float
    discount: float
    final_price: float
    
    class Config:
        from_attributes = True

