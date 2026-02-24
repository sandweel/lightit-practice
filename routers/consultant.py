"""
API endpoints для продавця-консультанта
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import crud
import schemas
import models
from database import get_db

router = APIRouter(prefix="/api/consultant", tags=["Consultant"])


@router.get("/orders", response_model=List[schemas.OrderListResponse])
def get_orders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Отримати список всіх замовлень
    """
    orders = crud.get_orders(db, skip=skip, limit=limit)
    return orders


@router.get("/orders/{order_id}", response_model=schemas.OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """
    Отримати інформацію про замовлення
    """
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Замовлення не знайдено")
    return order


@router.patch("/orders/{order_id}/complete", response_model=schemas.OrderResponse)
def complete_order(order_id: int, db: Session = Depends(get_db)):
    """
    Відзначити замовлення як виконане
    """
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Замовлення не знайдено")
    
    if order.status == models.OrderStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Замовлення вже виконано")
    
    if order.status == models.OrderStatus.PAID:
        raise HTTPException(status_code=400, detail="Неможливо виконати вже оплачене замовлення")
    
    order = crud.update_order_status(db, order_id, models.OrderStatus.COMPLETED)
    return order

