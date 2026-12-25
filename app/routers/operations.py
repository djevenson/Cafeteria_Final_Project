# Expose les opérations métier sous forme de routes HTTP.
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


# Décrit la quantité reçue lors de la modification du panier.
class Quantity(BaseModel):
    # Nombre d'unités de cet article.
    quantity: int = Field(ge=0)


# Décrit le montant du crédit simulé demandé.
class Credit(BaseModel):
    # Montant du mouvement de solde.
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


# Décrit le nouvel état demandé pour une commande.
class StatusChange(BaseModel):
    # État courant de cet élément dans son parcours.
    status: Literal["CONFIRMED", "PREPARING", "READY", "COMPLETED"]


# Renvoie le panier du client connecté.
@router.get("/cart")
def get_cart(db: Database, user: CurrentUser):
    return operations.read_cart(db, user.user_id)


# Transmet la quantité demandée au service du panier.
@router.put("/cart/items/{product_id}")
def set_item(product_id: int, data: Quantity, db: Database, user: CurrentUser):
    # Une quantité de zéro retire le produit.
    return operations.set_cart_item(db, user.user_id, product_id, data.quantity)


# Valide le panier, réserve le stock et enregistre le débit simulé.
@router.post("/checkout", status_code=201)
def checkout(db: Database, user: CurrentUser):
    return operations.checkout(db, user.user_id)


# Renvoie les commandes visibles par l'utilisateur courant.
@router.get("/orders")
def orders(db: Database, user: CurrentUser):
    return operations.list_orders(db, None if user.account_type == "ADMIN" else user.user_id)


# Transmet au service le nouvel état demandé pour la commande.
@router.put("/orders/{order_id}/status")
def change_status(order_id: int, data: StatusChange, db: Database, admin: Admin):
    return operations.advance_order(db, order_id, data.status)


# Enregistre le crédit simulé demandé pour un compte.
@router.post("/balances/{user_id}/credit")
def credit(user_id: int, data: Credit, db: Database, admin: Admin):
    # Crédit pédagogique, sans connexion bancaire.
    return operations.credit_balance(db, user_id, data.amount)


# Liste les mouvements de solde pour le compte demandé ou pour tous.
@router.get("/transactions")
def transactions(db: Database, user: CurrentUser):
    return operations.transactions(db, None if user.account_type == "ADMIN" else user.user_id)


# Renvoie les synthèses calculées par le service métier.
@router.get("/reports")
def reports(db: Database, admin: Admin):
    return operations.report(db)

