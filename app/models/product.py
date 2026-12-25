# Déclare les éléments Python de ce module.
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    Text,
    Numeric,
    Boolean,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


# Décrit un article du menu, son prix et son stock.
class Product(Base):

    __tablename__ = "products"

    # Contraintes et index appliqués à cette table.
    __table_args__ = (
        CheckConstraint(
            "price >= 0",
            name="ck_products_price",
        ),
        CheckConstraint(
            "quantity >= 0",
            name="ck_products_quantity",
        ),
    )

    # Identifiant du produit ou référence vers le catalogue.
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    # Identifiant de la catégorie ou référence vers celle-ci.
    category_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("categories.category_id"),
        nullable=False,
    )

    # Nom du produit, conservé dans la ligne historique si nécessaire.
    product_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    # Description facultative de cet élément.
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Chemin de l'image associée au produit.
    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # Prix courant du produit.
    price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    # Nombre d'unités de cet article.
    quantity: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False,
    )

    # Indique si le produit est proposé au menu.
    is_available: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        nullable=False,
    )

    # Date et heure de création enregistrées en base.
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    # Relation ORM permettant de parcourir les objets liés.
    category = relationship(
        "Category",
        back_populates="products",
    )

    # Relation ORM permettant de parcourir les objets liés.
    cart_items = relationship(
        "CartItem",
        back_populates="product",
    )

    # Relation ORM permettant de parcourir les objets liés.
    order_items = relationship(
        "OrderItem",
        back_populates="product",
    )