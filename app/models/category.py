from sqlalchemy import BigInteger, String, Text

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


class Category(Base):

    __tablename__ = "categories"

    category_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    category_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    products = relationship(
        "Product",
        back_populates="category",
    )