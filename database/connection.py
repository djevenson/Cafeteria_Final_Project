from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, Session

from app.core.config import settings



# 1. Construire l'URL PostgreSQL
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD.get_secret_value(),
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME,
)



# 2. Créer le moteur SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=settings.DEBUG,
)



# 3. Configurer les sessions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)



# 4. Dépendance FastAPI
def get_db():
    """
    Fournit une session SQLAlchemy à une route FastAPI.
    Ferme automatiquement la session après utilisation.
    """

    db: Session = SessionLocal()

    try:
        yield db

    finally:
        db.close()



# 5. Tester la connexion PostgreSQL


def check_database_connection() -> bool:
    """
    Vérifie si PostgreSQL répond.
    """

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return True

    except Exception:
        return False