from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


# 1. Schéma pour créer un produit
class ProductCreation(BaseModel):
    category_id: int = Field(gt=0)
    product_name: str = Field(
        min_length=1,
        max_length=150
    )
    description: str | None = None
    image_url: str | None = None
    price: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2
    )
    quantity: int = Field(
        default=0,
        ge=0
    )
    is_available: bool = True


# 2. Schéma pour retourner un produit
class ProductResponse(BaseModel):
    product_id: int
    category_id: int
    product_name: str
    description: str | None = None
    image_url: str | None = None
    price: Decimal
    quantity: int
    is_available: bool
    created_at: datetime
    model_config = ConfigDict(
        from_attributes=True
    )