"""Commandes avec paiement sur solde interne et remboursement atomique.

La base actuelle utilise transaction_type='DEBIT' pour un achat (pas PURCHASE).
Toute écriture prend les verrous dans l'ordre: utilisateur, commande/panier,
puis produits par ID croissant. Toutes les modifications sont validées ensemble.
"""
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.models.user import User
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.product import Product
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.transaction import Transaction
from app.schemas.order_shema import OrderResponse, OrderListResponse, OrderStatus

TRANSITIONS = {
    "PENDING": {"CONFIRMED"},
    "CONFIRMED": {"PREPARING"},
    "PREPARING": {"READY"},
    "READY": {"COMPLETED"},
    "COMPLETED": set(),
    "CANCELLED": set(),
}


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _rollback_error(db: Session, exc: Exception):
    db.rollback()
    if isinstance(exc, IntegrityError):
        raise HTTPException(409, "Conflit de base de données") from exc
    if isinstance(exc, SQLAlchemyError):
        raise HTTPException(500, "Erreur de base de données") from exc
    raise exc


def _read_order(db: Session, order_id: int) -> Order | None:
    return db.scalar(select(Order).options(selectinload(Order.items)).where(Order.order_id == order_id)
                     .execution_options(populate_existing=True))


def _as_response(order: Order) -> OrderResponse:
    return OrderResponse.model_validate(order)


def _lock_user(db: Session, user_id: int) -> User:
    user = db.scalar(select(User).where(User.user_id == user_id).with_for_update())
    if user is None:
        raise HTTPException(404, "Utilisateur introuvable")
    return user


def _lock_products(db: Session, ids: list[int]) -> dict[int, Product]:
    if not ids:
        return {}
    rows = db.scalars(select(Product).where(Product.product_id.in_(sorted(set(ids))))
                      .order_by(Product.product_id).with_for_update()
                      .execution_options(populate_existing=True)).all()
    return {row.product_id: row for row in rows}


def _record_transaction(db: Session, *, user_id: int, order_id: int,
                        kind: str, amount: Decimal, before: Decimal, after: Decimal) -> None:
    db.add(Transaction(
        user_id=user_id, order_id=order_id, transaction_type=kind,
        amount=amount, balance_before=before, balance_after=after,
        status="SUCCESS", reference=f"{kind}-{order_id}-{uuid4().hex}",
    ))


def create_order(db: Session, user_id: int, cart_id: int) -> OrderResponse:
    try:
        user = _lock_user(db, user_id)
        cart = db.scalar(select(Cart).where(Cart.cart_id == cart_id).with_for_update())
        if cart is None or cart.user_id != user_id:
            raise HTTPException(404, "Panier introuvable")
        if cart.status != "ACTIVE":
            raise HTTPException(409, "Panier déjà validé ou inactif")
        if db.scalar(select(Order.order_id).where(Order.cart_id == cart_id)) is not None:
            raise HTTPException(409, "Une commande existe déjà pour ce panier")
        cart_items = list(db.scalars(select(CartItem).where(CartItem.cart_id == cart_id)
                                     .order_by(CartItem.product_id)))
        if not cart_items:
            raise HTTPException(400, "Panier vide")
        products = _lock_products(db, [item.product_id for item in cart_items])
        total = Decimal("0.00")
        lines = []
        for item in cart_items:
            product = products.get(item.product_id)
            if product is None:
                raise HTTPException(404, "Produit introuvable")
            if not product.is_available:
                raise HTTPException(400, "Produit indisponible")
            if item.quantity <= 0 or product.quantity < item.quantity:
                raise HTTPException(400, "Stock insuffisant")
            subtotal = product.price * item.quantity
            total += subtotal
            lines.append(OrderItem(product_id=product.product_id,
                                   product_name=product.product_name,
                                   unit_price=product.price, quantity=item.quantity,
                                   subtotal=subtotal))
        if total <= 0:
            raise HTTPException(400, "Total de commande invalide")
        if user.balance < total:
            raise HTTPException(400, "Solde insuffisant")
        before = user.balance
        user.balance = before - total
        for item in cart_items:
            products[item.product_id].quantity -= item.quantity
        order = Order(user_id=user_id, cart_id=cart_id, total=total, status="PENDING")
        order.items = lines
        db.add(order)
        db.flush()  # Obtenir order_id sans commit.
        _record_transaction(db, user_id=user_id, order_id=order.order_id,
                            kind="DEBIT", amount=total, before=before, after=user.balance)
        cart.status = "CHECKED_OUT"
        cart.updated_at = _now()
        order_id = order.order_id
        db.commit()
        return _as_response(_read_order(db, order_id))
    except Exception as exc:
        _rollback_error(db, exc)


def get_order(db: Session, user_id: int, order_id: int, is_admin: bool = False) -> OrderResponse:
    order = _read_order(db, order_id)
    if order is None:
        raise HTTPException(404, "Commande introuvable")
    if not is_admin and order.user_id != user_id:
        raise HTTPException(403, "Accès interdit à cette commande")
    return _as_response(order)


def get_user_orders(db: Session, user_id: int, is_admin: bool,
                    skip: int = 0, limit: int = 100) -> OrderListResponse:
    if skip < 0 or not 1 <= limit <= 100:
        raise HTTPException(422, "Pagination invalide")
    filters = [] if is_admin else [Order.user_id == user_id]
    count = db.scalar(select(func.count()).select_from(Order).where(*filters)) or 0
    orders = db.scalars(select(Order).options(selectinload(Order.items))
                        .where(*filters).order_by(Order.created_at.desc(), Order.order_id.desc())
                        .offset(skip).limit(limit)).all()
    return OrderListResponse(orders=[_as_response(o) for o in orders],
                             total_orders=count, skip=skip, limit=limit)


def update_order_status(db: Session, order_id: int,
                        new_status: OrderStatus | str) -> OrderResponse:
    try:
        order = db.scalar(select(Order).where(Order.order_id == order_id).with_for_update())
        if order is None:
            raise HTTPException(404, "Commande introuvable")
        try:
            target = OrderStatus(new_status).value
        except ValueError as exc:
            raise HTTPException(422, "Statut invalide") from exc
        if target == "CANCELLED":
            raise HTTPException(409, "Utiliser la route d'annulation pour rembourser")
        if target not in TRANSITIONS.get(order.status, set()):
            raise HTTPException(400, "Transition de statut interdite")
        order.status = target
        db.commit()
        return _as_response(_read_order(db, order_id))
    except Exception as exc:
        _rollback_error(db, exc)


def cancel_order(db: Session, user_id: int, order_id: int,
                 is_admin: bool) -> OrderResponse:
    try:
        # Lire d'abord l'identité du propriétaire; puis verrouiller l'utilisateur
        # avant la commande, dans le même ordre que la création.
        owner_id = db.scalar(select(Order.user_id).where(Order.order_id == order_id))
        if owner_id is None:
            raise HTTPException(404, "Commande introuvable")
        if not is_admin and owner_id != user_id:
            raise HTTPException(403, "Accès interdit à cette commande")
        owner = _lock_user(db, owner_id)
        order = db.scalar(select(Order).where(Order.order_id == order_id).with_for_update()
                          .execution_options(populate_existing=True))
        if order is None:
            raise HTTPException(404, "Commande introuvable")
        if order.status == "CANCELLED":
            raise HTTPException(409, "Commande déjà annulée")
        if order.status == "COMPLETED":
            raise HTTPException(400, "Commande terminée")
        allowed = {"PENDING", "CONFIRMED"} if is_admin else {"PENDING"}
        if order.status not in allowed:
            raise HTTPException(400, "Annulation impossible à ce stade")
        # Protection supplémentaire: une transaction REFUND existante interdit
        # un second remboursement, même si le statut a été modifié manuellement.
        if db.scalar(select(Transaction.transaction_id).where(
            Transaction.order_id == order_id,
            Transaction.transaction_type == "REFUND",
            Transaction.status == "SUCCESS",
        )) is not None:
            raise HTTPException(409, "Commande déjà remboursée")
        items = list(db.scalars(select(OrderItem).where(OrderItem.order_id == order_id)
                                .order_by(OrderItem.product_id)))
        if not items:
            raise HTTPException(409, "Commande sans articles")
        # Un produit supprimé ne peut pas recevoir une restitution automatique.
        if any(item.product_id is None for item in items):
            raise HTTPException(409, "Produit supprimé : intervention manuelle nécessaire")
        products = _lock_products(db, [item.product_id for item in items])
        if len(products) != len({item.product_id for item in items}):
            raise HTTPException(409, "Produit introuvable pour restitution")
        before = owner.balance
        owner.balance = before + order.total
        for item in items:
            products[item.product_id].quantity += item.quantity
        order.status = "CANCELLED"
        _record_transaction(db, user_id=owner_id, order_id=order_id,
                            kind="REFUND", amount=order.total,
                            before=before, after=owner.balance)
        db.commit()
        return _as_response(_read_order(db, order_id))
    except Exception as exc:
        _rollback_error(db, exc)
