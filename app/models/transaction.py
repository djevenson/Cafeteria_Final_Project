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


# Conserve un mouvement de solde et les montants avant et après.
class Transaction(Base):

    __tablename__ = "transactions"

    # Contraintes et index appliqués à cette table.
    __table_args__ = (

    CheckConstraint(
        "transaction_type IN "
        "('CREDIT', 'DEBIT', 'REFUND', 'ADJUSTMENT')",
        name="ck_transactions_type",
    ),

    CheckConstraint(
        "status IN ('SUCCESS', 'FAILED')",
        name="ck_transactions_status",
    ),

    CheckConstraint(
        "amount > 0",
        name="ck_transactions_amount",
    ),

    CheckConstraint(
        """
        (
            status = 'FAILED'
            AND balance_after = balance_before
        )
        OR
        (
            status = 'SUCCESS'
            AND (
                (
                    transaction_type IN ('CREDIT', 'REFUND')
                    AND balance_after = balance_before + amount
                )
                OR
                (
                    transaction_type = 'DEBIT'
                    AND balance_after = balance_before - amount
                )
                OR
                (
                    transaction_type = 'ADJUSTMENT'
                    AND (
                        balance_after = balance_before + amount
                        OR
                        balance_after = balance_before - amount
                    )
                )
            )
        )
        """,
        name="ck_transactions_balance_consistency",
    ),
    )
    # Identifiant du mouvement de solde.
    transaction_id: Mapped[int] = mapped_column(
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

    # Identifiant de la commande ou référence vers celle-ci.
    order_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("orders.order_id"),
        nullable=True,
    )

    # Nature du mouvement de solde.
    transaction_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Montant du mouvement de solde.
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    # Solde avant le mouvement.
    balance_before: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    # Solde après le mouvement.
    balance_after: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    # État courant de cet élément dans son parcours.
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Référence permettant de distinguer les mouvements.
    reference: Mapped[str] = mapped_column(
        String(100),
        unique=True,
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
        back_populates="transactions",
    )

    # Relation ORM permettant de parcourir les objets liés.
    order = relationship(
        "Order",
        back_populates="transactions",
    )