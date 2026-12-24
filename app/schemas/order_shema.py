from datetime import datetime
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    PREPARING = "PREPARING"
    READY = "READY"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

class OrderCreation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cart_id: int = Field(gt=0)

class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    order_item_id: int = Field(gt=0)
    product_id: int | None = Field(default=None, gt=0)
    product_name: str
    unit_price: Decimal = Field(ge=0)
    quantity: int = Field(gt=0)
    subtotal: Decimal = Field(ge=0)

class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    order_id: int = Field(gt=0)
    user_id: int = Field(gt=0)
    cart_id: int = Field(gt=0)
    total: Decimal = Field(ge=0)
    status: OrderStatus
    created_at: datetime
    items: list[OrderItemResponse]

class OrderStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: OrderStatus

class OrderListResponse(BaseModel):
    orders: list[OrderResponse]
    total_orders: int = Field(ge=0)
    skip: int = Field(ge=0)
    limit: int = Field(ge=1)
