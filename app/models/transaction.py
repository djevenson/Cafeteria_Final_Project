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


class Transaction(Base):

    __tablename__ = "transactions"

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
    transaction_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.user_id"),
        nullable=False,
    )

    order_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("orders.order_id"),
        nullable=True,
    )

    transaction_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    balance_before: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    balance_after: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    reference: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="transactions",
    )

    order = relationship(
        "Order",
        back_populates="transactions",
    )