import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from starlette.templating import Jinja2Templates
from database import engine, Base, SessionLocal
from routers import cashier, consultant, accountant
from crud import get_products
import fixtures

BASE_DIR = Path(__file__).parent

# Створення таблиць в БД
Base.metadata.create_all(bind=engine)

# Автоматичне завантаження тестових даних, якщо база порожня
def init_db():
    """Ініціалізація бази даних тестовими даними"""
    db = SessionLocal()
    try:
        products = get_products(db, limit=1)
        if len(products) == 0:
            print("База даних порожня. Завантаження тестових продуктів...")
            fixtures.seed_products_data(db)
            print("Тестові продукти успішно завантажено!")
    except Exception as e:
        print(f"Помилка при ініціалізації бази даних: {e}")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Обробник подій життєвого циклу додатку"""
    init_db()
    yield

app = FastAPI()

# Налаштування CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Підключення статичних файлів та шаблонів
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Підключення роутерів
app.include_router(cashier.router)
app.include_router(consultant.router)
app.include_router(accountant.router)


@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    """Головна сторінка з вибором ролі"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/cashier", response_class=HTMLResponse)
def cashier_view(request: Request):
    """Сторінка касира"""
    return templates.TemplateResponse("cashier.html", {"request": request})


@app.get("/consultant", response_class=HTMLResponse)
def consultant_view(request: Request):
    """Сторінка продавця-консультанта"""
    return templates.TemplateResponse("consultant.html", {"request": request})


@app.get("/accountant", response_class=HTMLResponse)
def accountant_view(request: Request):
    """Сторінка бухгалтера"""
    return templates.TemplateResponse("accountant.html", {"request": request})


@app.get("/health")
def health_check():
    """Перевірка здоров'я додатку"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    # Запуск FastAPI через Uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
