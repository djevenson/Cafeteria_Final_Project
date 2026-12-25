"""Gestion des commandes et mouvements financiers atomiques."""
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy import select, func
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
from app.services import company_finance_service

TRANSITIONS = {"PENDING": {"CONFIRMED"}, "CONFIRMED": {"PREPARING"},
               "PREPARING": {"READY"}, "READY": {"COMPLETED"},
               "COMPLETED": set(), "CANCELLED": set()}


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _fail(db, exc):
    db.rollback()
    if isinstance(exc, IntegrityError):
        raise HTTPException(409, "Conflit de base de données") from exc
    if isinstance(exc, SQLAlchemyError):
        raise HTTPException(500, "Erreur de base de données") from exc
    raise exc


def _lock_user(db, user_id):
    user = db.scalar(select(User).where(User.user_id == user_id).with_for_update())
    if user is None:
        raise HTTPException(404, "Utilisateur introuvable")
    return user


def _lock_products(db, ids):
    products = db.scalars(select(Product).where(Product.product_id.in_(sorted(set(ids))))
                          .order_by(Product.product_id).with_for_update()
                          .execution_options(populate_existing=True)).all()
    return {p.product_id: p for p in products}


def _read_order(db, order_id):
    return db.scalar(select(Order).options(selectinload(Order.items))
                     .where(Order.order_id == order_id).execution_options(populate_existing=True))


def _response(order):
    return OrderResponse.model_validate(order)


def _client_transaction(db, user_id, order_id, kind, amount, before, after):
    db.add(Transaction(user_id=user_id, order_id=order_id,
                       transaction_type=kind, amount=amount,
                       balance_before=before, balance_after=after,
                       status="SUCCESS", reference=f"{kind}-{order_id}-{uuid4().hex}"))


def create_order(db: Session, user_id: int, cart_id: int) -> OrderResponse:
    try:
        # Consistent lock order: user, cart, products, company account.
        user = _lock_user(db, user_id)
        cart = db.scalar(select(Cart).where(Cart.cart_id == cart_id).with_for_update())
        if cart is None or cart.user_id != user_id:
            raise HTTPException(404, "Panier introuvable")
        if cart.status != "ACTIVE":
            raise HTTPException(409, "Panier inactif ou déjà validé")
        if db.scalar(select(Order.order_id).where(Order.cart_id == cart_id)) is not None:
            raise HTTPException(409, "Commande déjà créée pour ce panier")
        items = list(db.scalars(select(CartItem).where(CartItem.cart_id == cart_id)
                                .order_by(CartItem.product_id)))
        if not items:
            raise HTTPException(400, "Panier vide")
        products = _lock_products(db, [i.product_id for i in items])
        total = Decimal("0.00")
        lines = []
        for item in items:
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
            raise HTTPException(400, "Total invalide")
        if user.balance < total:
            raise HTTPException(400, "Solde insuffisant")
        before = user.balance
        user.balance = before - total
        for item in items:
            products[item.product_id].quantity -= item.quantity
        order = Order(user_id=user_id, cart_id=cart_id, total=total, status="PENDING")
        order.items = lines
        db.add(order)
        db.flush()  # order_id generated, no commit.
        _client_transaction(db, user_id, order.order_id, "DEBIT", total, before, user.balance)
        company_finance_service.record_order_payment(
            db=db, order_id=order.order_id, amount=total
        )  # MUST NOT commit or rollback internally.
        cart.status = "CHECKED_OUT"
        cart.updated_at = _now()
        order_id = order.order_id
        db.commit()  # Single commit for customer, stock, order, company.
        return _response(_read_order(db, order_id))
    except Exception as exc:
        _fail(db, exc)


def get_order(db: Session, user_id: int, order_id: int,
              is_admin: bool = False) -> OrderResponse:
    order = _read_order(db, order_id)
    if order is None:
        raise HTTPException(404, "Commande introuvable")
    if not is_admin and order.user_id != user_id:
        raise HTTPException(403, "Accès interdit")
    return _response(order)


def get_user_orders(db: Session, user_id: int, is_admin: bool,
                    skip: int = 0, limit: int = 100) -> OrderListResponse:
    if skip < 0 or not 1 <= limit <= 100:
        raise HTTPException(422, "Pagination invalide")
    filters = [] if is_admin else [Order.user_id == user_id]
    count = db.scalar(select(func.count()).select_from(Order).where(*filters)) or 0
    orders = db.scalars(select(Order).options(selectinload(Order.items))
                        .where(*filters).order_by(Order.created_at.desc(), Order.order_id.desc())
                        .offset(skip).limit(limit)).all()
    return OrderListResponse(orders=[_response(o) for o in orders],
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
            raise HTTPException(409, "Utiliser cancel_order pour rembourser")
        if target not in TRANSITIONS.get(order.status, set()):
            raise HTTPException(400, "Transition interdite")
        order.status = target
        db.commit()
        return _response(_read_order(db, order_id))
    except Exception as exc:
        _fail(db, exc)


def cancel_order(db: Session, user_id: int, order_id: int,
                 is_admin: bool) -> OrderResponse:
    try:
        owner_id = db.scalar(select(Order.user_id).where(Order.order_id == order_id))
        if owner_id is None:
            raise HTTPException(404, "Commande introuvable")
        if not is_admin and owner_id != user_id:
            raise HTTPException(403, "Accès interdit")
        owner = _lock_user(db, owner_id)
        order = db.scalar(select(Order).where(Order.order_id == order_id).with_for_update()
                          .execution_options(populate_existing=True))
        if order is None:
            raise HTTPException(404, "Commande introuvable")
        if order.status == "CANCELLED":
            raise HTTPException(409, "Déjà annulée")
        allowed = {"PENDING", "CONFIRMED"} if is_admin else {"PENDING"}
        if order.status not in allowed:
            raise HTTPException(400, "Annulation impossible")
        if db.scalar(select(Transaction.transaction_id).where(
            Transaction.order_id == order_id,
            Transaction.transaction_type == "REFUND",
            Transaction.status == "SUCCESS")) is not None:
            raise HTTPException(409, "Déjà remboursée")
        items = list(db.scalars(select(OrderItem).where(OrderItem.order_id == order_id)
                                .order_by(OrderItem.product_id)))
        if not items or any(i.product_id is None for i in items):
            raise HTTPException(409, "Restitution de stock impossible")
        products = _lock_products(db, [i.product_id for i in items])
        if len(products) != len({i.product_id for i in items}):
            raise HTTPException(409, "Produit manquant pour restitution")
        before = owner.balance
        owner.balance = before + order.total
        for item in items:
            products[item.product_id].quantity += item.quantity
        order.status = "CANCELLED"
        _client_transaction(db, owner_id, order_id, "REFUND", order.total,
                            before, owner.balance)
        # Company debit is part of the same atomic transaction.
        company_finance_service.record_order_refund(db=db, order_id=order_id)
        db.commit()
        return _response(_read_order(db, order_id))
    except Exception as exc:
        _fail(db, exc)
