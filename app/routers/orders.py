from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from database.connection import get_db
from app.routers.auth import get_current_user
from app.models.user import User
from app.services import order_service
from app.schemas.order_shema import (
    OrderCreation, OrderResponse, OrderStatusUpdate, OrderListResponse,
)

router = APIRouter(prefix="/orders", tags=["Orders"])
Db = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(data: OrderCreation, db: Db, user: CurrentUser):
    return order_service.create_order(db, user.user_id, data.cart_id)

@router.get("/", response_model=OrderListResponse)
def list_orders(db: Db, user: CurrentUser,
                skip: Annotated[int, Query(ge=0)] = 0,
                limit: Annotated[int, Query(ge=1, le=100)] = 100):
    return order_service.get_user_orders(
        db, user.user_id, user.account_type == "ADMIN", skip, limit
    )

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Db, user: CurrentUser):
    return order_service.get_order(
        db, user.user_id, order_id, user.account_type == "ADMIN"
    )

@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_status(order_id: int, data: OrderStatusUpdate, db: Db, user: CurrentUser):
    if user.account_type != "ADMIN":
        raise HTTPException(403, "Accès réservé aux administrateurs")
    return order_service.update_order_status(db, order_id, data.status)

@router.patch("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(order_id: int, db: Db, user: CurrentUser):
    return order_service.cancel_order(
        db, user.user_id, order_id, user.account_type == "ADMIN"
    )
