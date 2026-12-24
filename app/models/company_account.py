from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    BigInteger,
    Numeric,
    DateTime,
    CheckConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column
from database.base import Base


class CompanyAccount(Base):

    __tablename__ = "company_accounts"

    __table_args__ = (
        CheckConstraint(
            "balance >= 0",
            name="ck_company_accounts_balance",
        ),
    )

    company_account_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    balance: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )