from fastapi import FastAPI

app = FastAPI(
    title="Cafeteria API",
    description="API de gestion de la cafétéria",
    version="1.0.0"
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