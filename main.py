# Assemble l'application FastAPI, ses pages et ses routes.
from fastapi import FastAPI, Request
from app.core.config import settings
from app.routers.auth import router as auth_router
from app.routers.categories import router as category_router
from app.routers.products import router as product_router
from app.routers.operations import router as operations_router
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
# Prépare le dossier où les images de produits seront enregistrées.
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
# Indique à Jinja où lire les modèles HTML.
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")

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
# Rend accessibles les feuilles de style et le JavaScript du site.
app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")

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

# Affiche le modèle HTML du portail de la cafétéria.
@app.get("/site", include_in_schema=False)
def site(request: Request):
    return templates.TemplateResponse(request=request, name="menu.html", context={})

# Renvoie les liens utiles lorsqu'on ouvre la racine de l'API.
@app.get("/")
def home():
    return {
        "message": "Bienvenue sur Cafeteria API"
    }


# Indique que le processus HTTP répond.
@app.get("/health")
def health():
    return {
        "status": "ok",
        "message": "Cafeteria API fonctionne correctement"
    }
