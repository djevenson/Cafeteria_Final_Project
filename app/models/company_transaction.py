from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger, CheckConstraint, DateTime, ForeignKey, Index,
    Numeric, String, and_, func, text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


class CompanyTransaction(Base):
    __tablename__ = "company_transactions"

    __table_args__ = (
        CheckConstraint(
            "transaction_type IN ('ORDER_PAYMENT', 'REFUND', 'CASH_OUT')",
            name="ck_company_transactions_type",
        ),
        CheckConstraint("amount > 0", name="ck_company_transactions_amount"),
        CheckConstraint(
            "balance_before >= 0 AND balance_after >= 0",
            name="ck_company_transactions_balances_nonnegative",
        ),
        CheckConstraint(
            "(transaction_type = 'ORDER_PAYMENT' AND balance_after = balance_before + amount) "
            "OR (transaction_type IN ('REFUND', 'CASH_OUT') "
            "AND balance_after = balance_before - amount)",
            name="ck_company_transactions_balance_consistency",
        ),
        CheckConstraint(
            "transaction_type = 'CASH_OUT' OR order_id IS NOT NULL",
            name="ck_company_transactions_order_required",
        ),
        Index(
            "uq_company_transactions_order_payment",
            "order_id",
            unique=True,
            postgresql_where=text("transaction_type = 'ORDER_PAYMENT'"),
        ),
        Index(
            "uq_company_transactions_refund",
            "order_id",
            unique=True,
            postgresql_where=text("transaction_type = 'REFUND'"),
        ),
    )

    company_transaction_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    company_account_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("company_accounts.company_account_id"), nullable=False
    )
    order_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("orders.order_id"), nullable=True
    )
    transaction_type: Mapped[str] = mapped_column(String(30), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    balance_before: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    balance_after: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reference: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    company_account = relationship("CompanyAccount")
    order = relationship("Order")
