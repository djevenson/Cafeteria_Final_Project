"""Opérations de la cafétéria partagées par les routes et la CLI."""
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import User, Product, Cart, CartItem, Order, OrderItem, Transaction


def active_cart(db: Session, user_id: int) -> Cart:
    # Le verrou du compte sérialise les modifications de son panier.
    db.execute(select(User.user_id).where(User.user_id == user_id).with_for_update())
    cart = db.scalar(select(Cart).where(Cart.user_id == user_id, Cart.status == "ACTIVE").with_for_update())
    if cart is None:
        cart = Cart(user_id=user_id, status="ACTIVE")
        db.add(cart)
        db.flush()
    return cart


def cart_details(db: Session, cart: Cart) -> dict:
    rows = db.execute(
        select(CartItem, Product).join(Product, Product.product_id == CartItem.product_id)
        .where(CartItem.cart_id == cart.cart_id).order_by(CartItem.cart_item_id)
    ).all()
    items = [{"product_id": p.product_id, "name": p.product_name, "quantity": i.quantity,
              "unit_price": p.price, "subtotal": p.price * i.quantity} for i, p in rows]
    return {"cart_id": cart.cart_id, "status": cart.status, "items": items,
            "total": sum((i["subtotal"] for i in items), Decimal("0.00"))}


def read_cart(db: Session, user_id: int) -> dict:
    cart = active_cart(db, user_id)
    result = cart_details(db, cart)
    db.commit()
    return result


def set_cart_item(db: Session, user_id: int, product_id: int, quantity: int) -> dict:
    cart = active_cart(db, user_id)
    product = db.get(Product, product_id)
    if quantity > 0 and (not product or not product.is_available):
        raise HTTPException(404, "Produit indisponible")
    if quantity > 0 and quantity > product.quantity:
        raise HTTPException(409, "Stock insuffisant")
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.cart_id,
                                             CartItem.product_id == product_id))
    if quantity == 0:
        if item:
            db.delete(item)
    elif item:
        item.quantity = quantity
    else:
        db.add(CartItem(cart_id=cart.cart_id, product_id=product_id, quantity=quantity))
    db.flush()
    result = cart_details(db, cart)
    db.commit()
    return result


def checkout(db: Session, user_id: int) -> dict:
    # Une seule validation couvre le stock, le solde, la commande et le débit.
    user = db.scalar(select(User).where(User.user_id == user_id).with_for_update())
    if not user:
        raise HTTPException(404, "Utilisateur introuvable")
    cart = db.scalar(select(Cart).where(Cart.user_id == user_id, Cart.status == "ACTIVE").with_for_update())
    if not cart:
        raise HTTPException(409, "Panier vide")
    items = list(db.scalars(select(CartItem).where(CartItem.cart_id == cart.cart_id)))
    if not items:
        raise HTTPException(409, "Panier vide")
    ids = sorted(i.product_id for i in items)
    products = list(db.scalars(select(Product).where(Product.product_id.in_(ids))
                               .order_by(Product.product_id).with_for_update()))
    by_id = {p.product_id: p for p in products}
    total = Decimal("0.00")
    for item in items:
        product = by_id.get(item.product_id)
        if not product or not product.is_available or product.quantity < item.quantity:
            raise HTTPException(409, "Stock insuffisant ou produit indisponible")
        total += product.price * item.quantity
    if total <= 0:
        raise HTTPException(409, "Le total doit être supérieur à zéro")
    if user.balance < total:
        raise HTTPException(409, "Solde simulé insuffisant")
    order = Order(user_id=user_id, cart_id=cart.cart_id, total=total, status="PENDING")
    db.add(order)
    db.flush()
    for item in items:
        product = by_id[item.product_id]
        db.add(OrderItem(order_id=order.order_id, product_id=product.product_id,
                         product_name=product.product_name, unit_price=product.price,
                         quantity=item.quantity))
        product.quantity -= item.quantity
    before = user.balance
    user.balance = before - total
    cart.status = "CHECKED_OUT"
    db.add(Transaction(user_id=user_id, order_id=order.order_id, transaction_type="DEBIT",
                       amount=total, balance_before=before, balance_after=user.balance,
                       status="SUCCESS", reference=str(uuid4())))
    db.commit()
    return {"order_id": order.order_id, "total": total, "status": order.status,
            "balance": user.balance, "payment": "solde simulé"}


def credit_balance(db: Session, user_id: int, amount: Decimal) -> dict:
    user = db.scalar(select(User).where(User.user_id == user_id).with_for_update())
    if not user:
        raise HTTPException(404, "Utilisateur introuvable")
    before = user.balance
    user.balance = before + amount
    db.add(Transaction(user_id=user_id, transaction_type="CREDIT", amount=amount,
                       balance_before=before, balance_after=user.balance,
                       status="SUCCESS", reference=str(uuid4())))
    db.commit()
    return {"user_id": user_id, "balance": user.balance}


def order_details(db: Session, order: Order) -> dict:
    items = db.execute(select(OrderItem).where(OrderItem.order_id == order.order_id)).scalars()
    return {"order_id": order.order_id, "user_id": order.user_id, "status": order.status,
            "total": order.total, "created_at": order.created_at,
            "items": [{"name": i.product_name, "quantity": i.quantity,
                       "unit_price": i.unit_price, "subtotal": i.subtotal} for i in items]}


def list_orders(db: Session, user_id: int | None = None) -> list[dict]:
    query = select(Order).order_by(Order.created_at.desc(), Order.order_id.desc())
    if user_id is not None:
        query = query.where(Order.user_id == user_id)
    return [order_details(db, order) for order in db.scalars(query)]


def advance_order(db: Session, order_id: int, status: str) -> dict:
    order = db.scalar(select(Order).where(Order.order_id == order_id).with_for_update())
    if not order:
        raise HTTPException(404, "Commande introuvable")
    next_status = {"PENDING": "CONFIRMED", "CONFIRMED": "PREPARING",
                   "PREPARING": "READY", "READY": "COMPLETED"}
    if next_status.get(order.status) != status:
        raise HTTPException(409, "Transition de statut non autorisée")
    order.status = status
    result = order_details(db, order)
    db.commit()
    return result


def transactions(db: Session, user_id: int | None = None) -> list[dict]:
    query = select(Transaction).order_by(Transaction.created_at.desc())
    if user_id is not None:
        query = query.where(Transaction.user_id == user_id)
    return [{"transaction_id": t.transaction_id, "type": t.transaction_type,
             "amount": t.amount, "status": t.status, "order_id": t.order_id,
             "created_at": t.created_at} for t in db.scalars(query)]


def report(db: Session) -> dict:
    daily = db.execute(select(func.date(Order.created_at), func.count(Order.order_id),
                              func.sum(Order.total)).where(Order.status != "CANCELLED")
                       .group_by(func.date(Order.created_at)).order_by(func.date(Order.created_at).desc())).all()
    popular = db.execute(select(OrderItem.product_name, func.sum(OrderItem.quantity).label("quantity"))
                         .join(Order, Order.order_id == OrderItem.order_id)
                         .where(Order.status != "CANCELLED")
                         .group_by(OrderItem.product_name).order_by(func.sum(OrderItem.quantity).desc())
                         .limit(10)).all()
    return {"daily": [{"day": d, "orders": n, "total": t} for d, n, t in daily],
            "popular": [{"name": n, "quantity": q} for n, q in popular]}

