from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field



# ARTICLE DISPONIBLE
class CartItemResponse(BaseModel):

    cart_item_id: int
    product_id: int
    product_name: str

    quantity: int = Field(gt=0)

    unit_price: Decimal
    subtotal: Decimal

    model_config = ConfigDict(
        from_attributes=True
    )



# ARTICLE INDISPONIBLE
class UnavailableCartItem(BaseModel):

    cart_item_id: int
    product_id: int
    reason: str



# RÉPONSE DU PANIER


class CartResponse(BaseModel):

    cart_id: int
    user_id: int
    status: str

    created_at: datetime
    updated_at: datetime

    items: list[CartItemResponse] = Field(
        default_factory=list
    )

    unavailable_items: list[UnavailableCartItem] = Field(
        default_factory=list
    )

    has_unavailable_items: bool = False

    total: Decimal = Decimal("0.00")

    model_config = ConfigDict(
        from_attributes=True
    )



# TOTAL DU PANIER
class CartTotalResponse(BaseModel):
    cart_id: int
    total: Decimal
    item_count: int = Field(ge=0)