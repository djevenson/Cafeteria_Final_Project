# Déclare les éléments Python de ce module.
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


# Représente une commande issue d'un panier.
class Order(Base):

    __tablename__ = "orders"

    # Contraintes et index appliqués à cette table.
    __table_args__ = (
    CheckConstraint(
        "total >= 0",
        name="ck_orders_total",
    ),

    CheckConstraint(
        "status IN ("
        "'PENDING', "
        "'CONFIRMED', "
        "'PREPARING', "
        "'READY', "
        "'COMPLETED', "
        "'CANCELLED'"
        ")",
        name="ck_orders_status",
    ),
    )

    # Identifiant de la commande ou référence vers celle-ci.
    order_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    # Identifiant du compte ou référence vers son propriétaire.
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.user_id"),
        nullable=False,
    )

    # Identifiant du panier ou référence vers celui-ci.
    cart_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("carts.cart_id"),
        unique=True,
        nullable=False,
    )

    # Montant total de la commande.
    total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    # État courant de cet élément dans son parcours.
    status: Mapped[str] = mapped_column(
        String(30),
        default="PENDING",
        server_default="PENDING",
        nullable=False,
    )

    # Date et heure de création enregistrées en base.
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    # Relation ORM permettant de parcourir les objets liés.
    user = relationship(
        "User",
        back_populates="orders",
    )

    # Relation ORM permettant de parcourir les objets liés.
    cart = relationship(
        "Cart",
        back_populates="order",
    )

    # Relation ORM permettant de parcourir les objets liés.
    items = relationship(
        "OrderItem",
        back_populates="order",
    )

    # Relation ORM permettant de parcourir les objets liés.
    transactions = relationship(
        "Transaction",
        back_populates="order",
    )