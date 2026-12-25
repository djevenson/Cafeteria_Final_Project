# Déclare les éléments Python de ce module.
from sqlalchemy import BigInteger, String, Text

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


# Regroupe les produits du catalogue.
class Category(Base):

    __tablename__ = "categories"

    # Identifiant de la catégorie ou référence vers celle-ci.
    category_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    # Nom de la catégorie du catalogue.
    category_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    # Description facultative de cet élément.
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Relation ORM permettant de parcourir les objets liés.
    products = relationship(
        "Product",
        back_populates="category",
    )