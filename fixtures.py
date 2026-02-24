from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import models
import crud
import schemas


def seed_products_data(db: Session):
    """
    Створює тестові продукти для магазину техніки
    """
    products_data = [
        # Ноутбуки
        {"name": "Ноутбук ASUS ROG Strix", "price": 35000.0},
        {"name": "Ноутбук HP Pavilion", "price": 22000.0},
        {"name": "Ноутбук Lenovo ThinkPad", "price": 28000.0},
        {"name": "Ноутбук Dell XPS", "price": 45000.0},
        {"name": "Ноутбук Acer Aspire", "price": 18000.0},

        # Смартфони
        {"name": "Смартфон Samsung Galaxy S23", "price": 25000.0},
        {"name": "Смартфон iPhone 14", "price": 35000.0},
        {"name": "Смартфон Xiaomi Redmi Note", "price": 8000.0},
        {"name": "Смартфон Google Pixel", "price": 22000.0},
        {"name": "Смартфон OnePlus 11", "price": 20000.0},

        # Планшети
        {"name": "Планшет iPad Pro", "price": 30000.0},
        {"name": "Планшет Samsung Galaxy Tab", "price": 15000.0},
        {"name": "Планшет Lenovo Tab", "price": 10000.0},

        # Аудіо
        {"name": "Навушники Sony WH-1000XM5", "price": 12000.0},
        {"name": "Навушники AirPods Pro", "price": 8000.0},
        {"name": "Навушники JBL Tune", "price": 3000.0},
        {"name": "Колонка Bluetooth JBL", "price": 5000.0},
        {"name": "Мікрофон Blue Yeti", "price": 6000.0},

        # Периферія
        {"name": "Клавіатура механічна Logitech", "price": 3500.0},
        {"name": "Клавіатура Razer BlackWidow", "price": 4500.0},
        {"name": "Миша ігрова Logitech G Pro", "price": 2500.0},
        {"name": "Миша Razer DeathAdder", "price": 2000.0},
        {"name": "Килимок для миші", "price": 500.0},

        # Монітори
        {"name": "Монітор 27 дюймів ASUS", "price": 12000.0},
        {"name": "Монітор 24 дюйми Dell", "price": 6000.0},
        {"name": "Монітор 32 дюйми Samsung", "price": 18000.0},
        {"name": "Монітор 4K LG", "price": 15000.0},

        # Веб-камери та відео
        {"name": "Веб-камера Logitech C920", "price": 3500.0},
        {"name": "Веб-камера Razer Kiyo", "price": 4000.0},
        {"name": "Відеокарта NVIDIA RTX 4060", "price": 20000.0},
        {"name": "Відеокарта AMD RX 6700", "price": 18000.0},

        # Накопичувачі
        {"name": "SSD 1TB Samsung", "price": 3000.0},
        {"name": "SSD 500GB Kingston", "price": 2000.0},
        {"name": "Жорсткий диск 2TB Seagate", "price": 2500.0},
    ]

    # Створюємо деякі продукти зі старими датами (для тестування знижок)
    products = []
    for i, product_data in enumerate(products_data):
        product = schemas.ProductCreate(**product_data)
        db_product = crud.create_product(db, product)

        # Перші 10 продуктів робимо старими (більше місяця) для тестування знижок
        if i < 10:
            old_date = datetime.now() - timedelta(days=35)
            db_product.created_at = old_date
            db.add(db_product)
            db.commit()
            db.refresh(db_product)

        products.append(db_product)

    return products

