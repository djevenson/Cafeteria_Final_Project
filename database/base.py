# Déclare la base commune des modèles SQLAlchemy.
from sqlalchemy.orm import DeclarativeBase


# Classe commune dont héritent les modèles SQLAlchemy.
class Base(DeclarativeBase):
    pass