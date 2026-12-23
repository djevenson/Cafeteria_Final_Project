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


class Order(Base):

    __tablename__ = "orders"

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

    order_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.user_id"),
        nullable=False,
    )

    cart_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("carts.cart_id"),
        unique=True,
        nullable=False,
    )

    total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="PENDING",
        server_default="PENDING",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="orders",
    )

    cart = relationship(
        "Cart",
        back_populates="order",
    )

    items = relationship(
        "OrderItem",
        back_populates="order",
    )

    transactions = relationship(
        "Transaction",
        back_populates="order",
    )