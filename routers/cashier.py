"""
API endpoints для касира
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import crud
import schemas
import models
from database import get_db

router = APIRouter(prefix="/api/cashier", tags=["Cashier"])


@router.post("/orders", response_model=schemas.OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    """
    Створити нове замовлення (тільки один продукт в замовленні)
    """
    try:
        db_order = crud.create_order(db, order)
        # Завантажуємо пов'язаний продукт
        db.refresh(db_order)
        return db_order
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/orders/{order_id}", response_model=schemas.OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """
    Отримати інформацію про замовлення
    """
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Замовлення не знайдено")
    return order


@router.post("/orders/{order_id}/invoice", response_model=schemas.InvoiceResponse, status_code=status.HTTP_201_CREATED)
def create_invoice(order_id: int, db: Session = Depends(get_db)):
    """
    Створити рахунок для замовлення (тільки якщо замовлення виконано)
    """
    try:
        invoice = crud.create_invoice(db, order_id)
        db.refresh(invoice)
        return invoice
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/orders/{order_id}/pay", response_model=schemas.OrderResponse)
def pay_order(order_id: int, db: Session = Depends(get_db)):
    """
    Прийняти оплату та змінити статус замовлення на "оплачено"
    """
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Замовлення не знайдено")
    
    # Перевіряємо, що рахунок створений
    invoice = crud.get_invoice_by_order(db, order_id)
    if not invoice:
        raise HTTPException(status_code=400, detail="Рахунок має бути створений перед оплатою")
    
    # Змінюємо статус на оплачено
    order = crud.update_order_status(db, order_id, models.OrderStatus.PAID)
    return order


@router.get("/products", response_model=List[schemas.ProductResponse])
def get_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Отримати список продуктів
    """
    products = crud.get_products(db, skip=skip, limit=limit)
    return products


@router.post("/products/seed", status_code=status.HTTP_201_CREATED)
def seed_products(db: Session = Depends(get_db)):
    """
    Завантажити тестові продукти (фікстури)
    """
    import fixtures
    
    products = fixtures.seed_products_data(db)
    return {
        "message": f"Створено {len(products)} продуктів",
        "products": [{"id": p.id, "name": p.name, "price": p.price} for p in products]
    }

