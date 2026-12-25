# Déclare les éléments Python de ce module.
from sqlalchemy import (
    BigInteger,
    Integer,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


# Associe un produit à une quantité dans un panier.
class CartItem(Base):

    __tablename__ = "cart_items"

    # Contraintes et index appliqués à cette table.
    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="ck_cart_items_quantity",
        ),
        UniqueConstraint(
            "cart_id",
            "product_id",
            name="uq_cart_items_cart_product",
        ),
    )

    # Identifiant de la ligne de panier.
    cart_item_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    # Identifiant du panier ou référence vers celui-ci.
    cart_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("carts.cart_id"),
        nullable=False,
    )

    # Identifiant du produit ou référence vers le catalogue.
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("products.product_id"),
        nullable=False,
    )

    # Nombre d'unités de cet article.
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Relation ORM permettant de parcourir les objets liés.
    cart = relationship(
        "Cart",
        back_populates="items",
    )

    # Relation ORM permettant de parcourir les objets liés.
    product = relationship(
        "Product",
        back_populates="cart_items",
    )