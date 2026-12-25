# Prépare les sessions SQLAlchemy utilisées par les opérations métier.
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
# Fournit une session de base de données à la route puis la ferme.
def get_db():
    """
    Fournit une session SQLAlchemy à une route FastAPI.
    Ferme automatiquement la session après utilisation.
    """

    # Ouvre une session pour la requête en cours.
    db: Session = SessionLocal()

    try:
        # Fournit la session à la route qui l'a demandée.
        yield db

    finally:
        # Libère la session même si la route rencontre une erreur.
        db.close()



# 5. Tester la connexion PostgreSQL


# Vérifie si PostgreSQL répond à une requête simple.
def check_database_connection() -> bool:
    """
    Vérifie si PostgreSQL répond.
    """

    try:
        # Ouvre une connexion temporaire pour la vérification.
        with engine.connect() as connection:
            # Exécute une lecture minimale pour vérifier la connexion.
            connection.execute(text("SELECT 1"))

        return True

    except Exception:
        return False