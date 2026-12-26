from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.core.config import settings
from app.routers.auth import router as auth_router
from app.routers.categories import router as category_router
from app.routers.products import router as product_router
from app.routers.carts import router as cart_router
from app.routers.orders import router as order_router
from app.routers.transactions import router as tranx_router
from app.routers.company_finance import router as finance_router
from app.routers.users import router as user_router


BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

app = FastAPI(
    title=settings.APP_NAME,
    description="API de gestion de la cafétéria",
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

app.mount(
    "/app", 
    StaticFiles(directory="frontend", html=True), 
    name="frontend"
)

app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads",
)

app.include_router(
    auth_router,
    prefix="/auth",
)

app.include_router(
    user_router,
    prefix="/users"
)

app.include_router(
    category_router,
    prefix="/categories"    
)

app.include_router(
    product_router,
    prefix="/products"
)

app.include_router(
    cart_router,
    prefix="/carts"
)

app.include_router(
    order_router,
    prefix="/orders"
)

app.include_router(
    tranx_router,
    prefix="/transactions"
)

app.include_router(
    finance_router,
    prefix="/company-finance"
)

@app.get("/")
def home():
    return {
        "message": "Bienvenue sur Cafeteria API"
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "message": "Cafeteria API fonctionne correctement"
    }