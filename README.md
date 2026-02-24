# Система управління замовленнями в магазині техніки

REST API для управління замовленнями в магазині техніки з використанням FastAPI та MySQL/MariaDB.

## Швидкий старт з Docker Compose (рекомендовано)

### Передумови

- **Ubuntu 22.04** або новіша версія
- Права суперкористувача (**sudo**)
- Встановлений **docker** з плагіном **compose**

### 1. Встановлення Docker та Docker Compose на Ubuntu
Встановіть docker згідно з інструкцією на офіційному сайті: https://docs.docker.com/engine/install/ubuntu/#install-using-the-repository

### 2. Клонування репозиторію

```bash
git clone https://github.com/sandweel/lightit-practice.git
cd lightit-practice
```

### 3. Налаштування змінних оточення

Створіть файл `.env` в корені проекту. Приклад змінних є у файлі `.env_example`:


Додайте наступний вміст до `.env`:

```env
DB_HOST=localhost
DB_PORT=3303
DB_USER=app
DB_PASSWORD=passwd
DB_NAME=app
```

**Примітка:** При запуску через Docker Compose, `DB_HOST` автоматично зміниться на `db` (ім'я сервісу в Docker network).

### 4. Запуск додатку через Docker Compose

#### Запуск у фоновому режимі:

```bash
docker compose up -d
```

#### Перегляд логів:

```bash
docker compose logs -f
```

#### Перевірка статусу контейнерів:

```bash
docker compose ps
```

### 5. Доступ до додатку

Після успішного запуску додаток буде доступний за адресою:

- **Веб-інтерфейс:** http://localhost:8000

### 7. Ініціалізація даних

Після першого запуску:
- База даних створюється автоматично
- Тестові продукти завантажуються автоматично (якщо база порожня)

Для повторного завантаження тестових продуктів:

```bash
curl -X POST http://localhost:8000/api/cashier/products/seed
```

Або через веб-інтерфейс: http://localhost:8000 → Касир → "Завантажити тестові продукти"

## Локальна установка (без Docker)

### 1. Встановлення залежностей

```bash
sudo apt install -y python3-pip python3-venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Налаштування бази даних

Встановіть MariaDB сервер, якщо його немає
```bash
sudo apt install mariadb-server
sudo systemctl start mariadb
sudo systemctl status mariadb
```
Створіть базу даних MySQL:

```sql
CREATE DATABASE tech_store_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Налаштування змінних оточення

Створіть файл `.env` в корені проекту:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=tech_store_db
```

### 4. Запуск додатку

```bash
python3 main.py
```

Або через uvicorn:

```bash
uvicorn main:app --reload
```

Додаток буде доступний за адресою: http://localhost:8000

## Ролі та endpoints

### Касир (Cashier)
- `GET /api/cashier/products` - Отримати список продуктів
- `POST /api/cashier/orders` - Створити замовлення
- `GET /api/cashier/orders/{order_id}` - Отримати замовлення
- `POST /api/cashier/orders/{order_id}/invoice` - Створити рахунок
- `PATCH /api/cashier/orders/{order_id}/pay` - Прийняти оплату
- `POST /api/cashier/products/seed` - Завантажити тестові продукти

### Продавець-консультант (Consultant)
- `GET /api/consultant/orders` - Отримати список замовлень
- `GET /api/consultant/orders/{order_id}` - Отримати замовлення
- `PATCH /api/consultant/orders/{order_id}/complete` - Відзначити замовлення як виконане

### Бухгалтер (Accountant)
- `GET /api/accountant/orders` - Отримати всі замовлення з фільтрацією за датами
  - Параметри: `start_date` і `end_date` (формат: YYYY-MM-DD)
- `GET /api/accountant/orders/{order_id}/invoice-details` - Отримати детальну інформацію про рахунок

## Статуси замовлень

- `created` - Замовлення створено
- `completed` - Замовлення виконано консультантом
- `paid` - Замовлення оплачено

## Механізм знижок

Якщо продукт був створений більше одного місяця тому від поточної дати, на нього автоматично застосовується знижка 20%.

## Postman колекція

### Як імпортувати:

1. **Відкрийте Postman**
2. **Натисніть "Import"** (кнопка в лівому верхньому куті або File → Import)
3. **Виберіть файл** `postman_collection.json` з кореня проекту
4. **Натисніть "Import"**

### Використання:

Після імпорту ви побачите колекцію **"Tech Store Order Management API"** з трьома папками:
- **Cashier** - endpoints для касира
- **Consultant** - endpoints для консультанта  
- **Accountant** - endpoints для бухгалтера

Кожен запит можна запустити, натиснувши кнопку **"Send"**.
