from fastapi import FastAPI
from app.core.config import settings
from app.routers.auth import router as auth_router
from app.routers.categories import router as category_router
from app.routers.products import router as product_router
from app.routers.operations import router as operations_router
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

app = FastAPI(
    title=settings.APP_NAME,
    description="API de gestion de la cafétéria",
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads",
)
app.mount("/site-assets", StaticFiles(directory=BASE_DIR / "web"), name="site-assets")

app.include_router(
    auth_router,
    prefix="/auth",
)
app.include_router(
    category_router,
)

app.include_router(
    product_router,
)
app.include_router(operations_router)

@app.get("/site", include_in_schema=False)
def site():
    return FileResponse(BASE_DIR / "web" / "index.html")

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
