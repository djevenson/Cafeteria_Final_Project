from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from database.connection import get_db
from app.routers.auth import get_current_user
from app.models.user import User
from app.services import cart_service
from app.schemas.cart_shema import CartResponse, CartTotalResponse


router = APIRouter(
    prefix="/cart", 
    tags=["Cart"]
    )

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


class AddCartItemRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, gt=0)


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(gt=0)


# Routes statiques avant /{cart_id}.
@router.get("/active", response_model=CartResponse)
def get_active_cart(db: DbSession, current_user: CurrentUser):
    cart = cart_service.get_active_cart(db=db, user_id=current_user.user_id)
    return cart_service.get_cart(db=db, user_id=current_user.user_id, cart_id=cart.cart_id)


@router.post("/items", response_model=CartResponse, status_code=status.HTTP_200_OK)
def add_item(data: AddCartItemRequest, db: DbSession, current_user: CurrentUser):
    return cart_service.add_item_to_cart(
        db=db, user_id=current_user.user_id,
        product_id=data.product_id, quantity=data.quantity,
    )


@router.put("/{cart_id}/items/{cart_item_id}", response_model=CartResponse)
def update_item(cart_id: int, cart_item_id: int, data: UpdateCartItemRequest,
                db: DbSession, current_user: CurrentUser):
    return cart_service.update_cart_item(
        db=db, user_id=current_user.user_id, cart_id=cart_id,
        cart_item_id=cart_item_id, quantity=data.quantity,
    )


@router.delete("/{cart_id}/items/{cart_item_id}", response_model=CartResponse)
def remove_item(cart_id: int, cart_item_id: int, db: DbSession, current_user: CurrentUser):
    return cart_service.remove_item_from_cart(
        db=db, user_id=current_user.user_id,
        cart_id=cart_id, cart_item_id=cart_item_id,
    )


@router.delete("/{cart_id}/items", response_model=CartResponse)
def clear_items(cart_id: int, db: DbSession, current_user: CurrentUser):
    return cart_service.clear_cart(db=db, user_id=current_user.user_id, cart_id=cart_id)


@router.get("/{cart_id}/total", response_model=CartTotalResponse)
def get_total(cart_id: int, db: DbSession, current_user: CurrentUser):
    return cart_service.get_cart_total(db=db, user_id=current_user.user_id, cart_id=cart_id)


@router.get("/{cart_id}", response_model=CartResponse)
def get_cart(cart_id: int, db: DbSession, current_user: CurrentUser):
    return cart_service.get_cart(db=db, user_id=current_user.user_id, cart_id=cart_id)
