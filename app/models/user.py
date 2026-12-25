# Déclare les éléments Python de ce module.
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    String,
    Numeric,
    Boolean,
    DateTime,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


# Représente un compte et son solde courant.
class User(Base):

    __tablename__ = "users"

    # Contraintes et index appliqués à cette table.
    __table_args__ = (
        CheckConstraint(
            "account_type IN ('CLIENT', 'ADMIN')",
            name="ck_users_account_type",
        ),
        CheckConstraint(
            "balance >= 0",
            name="ck_users_balance",
        ),
    )

    # Identifiant du compte ou référence vers son propriétaire.
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    # Prénom affiché pour le compte.
    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Nom affiché pour le compte.
    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Nom utilisé pour identifier le compte dans l'application.
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # Solde simulé actuellement disponible.
    balance: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        server_default="0.00",
        nullable=False,
    )

    # Type de compte utilisé par les parcours de l'application.
    account_type: Mapped[str] = mapped_column(
        String(20),
        default="CLIENT",
        server_default="CLIENT",
        nullable=False,
    )

    # Indique si le compte est actif.
    is_active: Mapped[bool] = mapped_column(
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
    carts = relationship(
        "Cart",
        back_populates="user",
    )

    # Relation ORM permettant de parcourir les objets liés.
    orders = relationship(
        "Order",
        back_populates="user",
    )

    # Relation ORM permettant de parcourir les objets liés.
    transactions = relationship(
        "Transaction",
        back_populates="user",
    )