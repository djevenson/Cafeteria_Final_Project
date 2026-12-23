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


class Cart(Base):

    __tablename__ = "carts"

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

    cart_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.user_id"),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="ACTIVE",
        server_default="ACTIVE",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="carts",
    )

    items = relationship(
        "CartItem",
        back_populates="cart",
    )

    order = relationship(
        "Order",
        back_populates="cart",
        uselist=False,
    )