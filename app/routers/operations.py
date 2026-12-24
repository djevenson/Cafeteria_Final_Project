"""Routes des paniers, commandes, soldes simulés et rapports."""
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.models import User
from app.routers.auth import get_current_user
from app.routers.categories import require_admin
from app.services import operations_service as operations
from database.connection import get_db

router = APIRouter(tags=["Opérations"])
Database = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
Admin = Annotated[User, Depends(require_admin)]


class Quantity(BaseModel):
    quantity: int = Field(ge=0)


class Credit(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class StatusChange(BaseModel):
    status: Literal["CONFIRMED", "PREPARING", "READY", "COMPLETED"]


@router.get("/cart")
def get_cart(db: Database, user: CurrentUser):
    return operations.read_cart(db, user.user_id)


@router.put("/cart/items/{product_id}")
def set_item(product_id: int, data: Quantity, db: Database, user: CurrentUser):
    # Une quantité de zéro retire le produit.
    return operations.set_cart_item(db, user.user_id, product_id, data.quantity)


@router.post("/checkout", status_code=201)
def checkout(db: Database, user: CurrentUser):
    return operations.checkout(db, user.user_id)


@router.get("/orders")
def orders(db: Database, user: CurrentUser):
    return operations.list_orders(db, None if user.account_type == "ADMIN" else user.user_id)


@router.put("/orders/{order_id}/status")
def change_status(order_id: int, data: StatusChange, db: Database, admin: Admin):
    return operations.advance_order(db, order_id, data.status)


@router.post("/balances/{user_id}/credit")
def credit(user_id: int, data: Credit, db: Database, admin: Admin):
    # Crédit pédagogique, sans connexion bancaire.
    return operations.credit_balance(db, user_id, data.amount)


@router.get("/transactions")
def transactions(db: Database, user: CurrentUser):
    return operations.transactions(db, None if user.account_type == "ADMIN" else user.user_id)


@router.get("/reports")
def reports(db: Database, admin: Admin):
    return operations.report(db)

