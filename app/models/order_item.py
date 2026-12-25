# Déclare les éléments Python de ce module.
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    Numeric,
    ForeignKey,
    CheckConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


# Conserve les détails et le prix du produit au moment de la commande.
class OrderItem(Base):

    __tablename__ = "order_items"

    # Contraintes et index appliqués à cette table.
    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="ck_order_items_quantity",
        ),
        CheckConstraint(
            "unit_price >= 0",
            name="ck_order_items_unit_price",
        ),
        CheckConstraint(
            "subtotal >= 0",
            name="ck_order_items_subtotal",
        ),
    )

    # Identifiant de la ligne de commande.
    order_item_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    # Identifiant de la commande ou référence vers celle-ci.
    order_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("orders.order_id"),
        nullable=False,
    )

    # Identifiant du produit ou référence vers le catalogue.
    product_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "products.product_id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    # Nom du produit, conservé dans la ligne historique si nécessaire.
    product_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    # Prix unitaire conservé au moment de la commande.
    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    # Nombre d'unités de cet article.
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Montant de la ligne, calculé avec la quantité et le prix unitaire.
    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    # Relation ORM permettant de parcourir les objets liés.
    order = relationship(
        "Order",
        back_populates="items",
    )

    # Relation ORM permettant de parcourir les objets liés.
    product = relationship(
        "Product",
        back_populates="order_items",
    )