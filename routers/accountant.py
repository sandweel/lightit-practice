"""
API endpoints для бухгалтера
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import crud
import schemas
import models
from database import get_db

router = APIRouter(prefix="/api/accountant", tags=["Accountant"])


@router.get("/orders", response_model=List[schemas.OrderResponse])
def get_orders(
    start_date: Optional[str] = Query(None, description="Початкова дата (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="Кінцева дата (YYYY-MM-DD)"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Отримати всі замовлення з можливістю фільтрації за датами.
    Бухгалтер може вказати проміжок дат для отримання замовлень.
    """
    if start_date and end_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            # Додаємо час до кінця дня
            end = end.replace(hour=23, minute=59, second=59)
            
            if start > end:
                raise HTTPException(
                    status_code=400, 
                    detail="Початкова дата має бути раніше кінцевої дати"
                )
            
            orders = crud.get_orders_by_date_range(db, start, end, skip=skip, limit=limit)
        except ValueError as e:
            raise HTTPException(
                status_code=400, 
                detail=f"Невірний формат дати. Використовуйте YYYY-MM-DD. Помилка: {str(e)}"
            )
    else:
        orders = crud.get_orders(db, skip=skip, limit=limit)
    
    return orders


@router.get("/orders/{order_id}/invoice-details", response_model=schemas.InvoiceDetailResponse)
def get_invoice_details(order_id: int, db: Session = Depends(get_db)):
    """
    Отримати детальну інформацію про рахунок для замовлення
    """
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Замовлення не знайдено")
    
    invoice = crud.get_invoice_by_order(db, order_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Рахунок не знайдено для цього замовлення")
    
    # Розраховуємо фінальну ціну зі знижкою
    product = order.product
    discount_amount = product.price * (order.discount / 100)
    final_price = product.price - discount_amount
    
    return schemas.InvoiceDetailResponse(
        invoice_id=invoice.id,
        invoice_date=invoice.created_at,
        order_date=order.created_at,
        product_name=product.name,
        product_price=product.price,
        discount=order.discount,
        final_price=final_price
    )

