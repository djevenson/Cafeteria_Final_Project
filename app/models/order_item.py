from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    Numeric,
    ForeignKey,
    CheckConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


class OrderItem(Base):

    __tablename__ = "order_items"

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="ck_order_items_quantity",
        ),
        CheckConstraint(
            "unit_price >= 0",
            name="ck_order_items_unit_price",
        ),
        CheckConstraint(
            "subtotal >= 0",
            name="ck_order_items_subtotal",
        ),
    )

    order_item_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    order_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("orders.order_id"),
        nullable=False,
    )

    product_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "products.product_id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    product_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    order = relationship(
        "Order",
        back_populates="items",
    )

    product = relationship(
        "Product",
        back_populates="order_items",
    )