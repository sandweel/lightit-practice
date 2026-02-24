from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timedelta
from typing import List, Optional
import models
import schemas


def calculate_discount(product: models.Product) -> float:
    """
    Розраховує знижку для продукту.
    Якщо продукт створений більше місяця тому - знижка 20%
    """
    one_month_ago = datetime.now() - timedelta(days=30)
    if product.created_at < one_month_ago:
        return 20.0
    return 0.0


def get_product(db: Session, product_id: int) -> Optional[models.Product]:
    """Отримати продукт за ID"""
    return db.query(models.Product).filter(models.Product.id == product_id).first()


def get_products(db: Session, skip: int = 0, limit: int = 100) -> List[models.Product]:
    """Отримати список продуктів"""
    return db.query(models.Product).offset(skip).limit(limit).all()


def create_product(db: Session, product: schemas.ProductCreate) -> models.Product:
    """Створити продукт"""
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def create_order(db: Session, order: schemas.OrderCreate) -> models.Order:
    """Створити замовлення"""
    # Отримуємо продукт
    product = get_product(db, order.product_id)
    if not product:
        raise ValueError(f"Продукт з id {order.product_id} не знайдено")

    # Розраховуємо знижку
    discount = calculate_discount(product)

    # Створюємо замовлення
    db_order = models.Order(
        product_id=order.product_id,
        discount=discount,
        status=models.OrderStatus.CREATED
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    # Завантажуємо пов'язаний продукт
    db_order = db.query(models.Order).options(
        joinedload(models.Order.product)
    ).filter(models.Order.id == db_order.id).first()
    return db_order


def get_order(db: Session, order_id: int) -> Optional[models.Order]:
    """Отримати замовлення за ID з завантаженням пов'язаного продукту"""
    return db.query(models.Order).options(
        joinedload(models.Order.product)
    ).filter(models.Order.id == order_id).first()


def get_orders(db: Session, skip: int = 0, limit: int = 100) -> List[models.Order]:
    """Отримати список замовлень з завантаженням пов'язаних продуктів"""
    return db.query(models.Order).options(
        joinedload(models.Order.product)
    ).offset(skip).limit(limit).all()


def get_orders_by_date_range(
    db: Session, 
    start_date: datetime, 
    end_date: datetime,
    skip: int = 0, 
    limit: int = 100
) -> List[models.Order]:
    """Отримати замовлення за період з завантаженням пов'язаних продуктів"""
    return db.query(models.Order).options(
        joinedload(models.Order.product)
    ).filter(
        models.Order.created_at >= start_date,
        models.Order.created_at <= end_date
    ).offset(skip).limit(limit).all()


def update_order_status(db: Session, order_id: int, status: models.OrderStatus) -> Optional[models.Order]:
    """Оновити статус замовлення"""
    order = get_order(db, order_id)
    if not order:
        return None

    order.status = status
    db.commit()
    db.refresh(order)
    return order


def create_invoice(db: Session, order_id: int) -> models.Invoice:
    """Створити рахунок для замовлення"""
    order = get_order(db, order_id)
    if not order:
        raise ValueError(f"Замовлення з id {order_id} не знайдено")
    
    if order.status != models.OrderStatus.COMPLETED:
        raise ValueError("Замовлення має бути виконано перед створенням рахунку")
    
    # Перевіряємо, чи не створений вже рахунок
    existing_invoice = db.query(models.Invoice).options(
        joinedload(models.Invoice.order).joinedload(models.Order.product)
    ).filter(models.Invoice.order_id == order_id).first()
    if existing_invoice:
        return existing_invoice
    
    db_invoice = models.Invoice(order_id=order_id)
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    # Завантажуємо пов'язане замовлення та продукт
    db_invoice = db.query(models.Invoice).options(
        joinedload(models.Invoice.order).joinedload(models.Order.product)
    ).filter(models.Invoice.id == db_invoice.id).first()
    return db_invoice


def get_invoice_by_order(db: Session, order_id: int) -> Optional[models.Invoice]:
    """Отримати рахунок за ID замовлення з завантаженням пов'язаного замовлення та продукту"""
    return db.query(models.Invoice).options(
        joinedload(models.Invoice.order).joinedload(models.Order.product)
    ).filter(models.Invoice.order_id == order_id).first()

