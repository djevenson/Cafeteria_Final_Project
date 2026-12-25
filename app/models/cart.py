# Déclare les éléments Python de ce module.
from datetime import datetime
from sqlalchemy import Index, text

from sqlalchemy import (
    BigInteger,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


# Représente un panier appartenant à un utilisateur.
class Cart(Base):

    __tablename__ = "carts"

    # Contraintes et index appliqués à cette table.
    __table_args__ = (
    CheckConstraint(
        "status IN ('ACTIVE', 'CHECKED_OUT', 'ABANDONED')",
        name="ck_carts_status",
    ),

    Index(
        "uq_carts_one_active_per_user",
        "user_id",
        unique=True,
        postgresql_where=text("status = 'ACTIVE'"),
    ),
    )

    # Identifiant du panier ou référence vers celui-ci.
    cart_id: Mapped[int] = mapped_column(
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

    # État courant de cet élément dans son parcours.
    status: Mapped[str] = mapped_column(
        String(20),
        default="ACTIVE",
        server_default="ACTIVE",
        nullable=False,
    )

    # Date et heure de création enregistrées en base.
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    # Date de la dernière modification du panier.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relation ORM permettant de parcourir les objets liés.
    user = relationship(
        "User",
        back_populates="carts",
    )

    # Relation ORM permettant de parcourir les objets liés.
    items = relationship(
        "CartItem",
        back_populates="cart",
    )

    # Relation ORM permettant de parcourir les objets liés.
    order = relationship(
        "Order",
        back_populates="cart",
        uselist=False,
    )