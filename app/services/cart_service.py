from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models.user import User
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.product import Product
from app.schemas.cart_shema import (
    CartItemResponse, UnavailableCartItem, CartResponse, CartTotalResponse,
)


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _lock_user(db: Session, user_id: int) -> None:
    user = db.scalar(select(User).where(User.user_id == user_id).with_for_update())
    if user is None:
        raise HTTPException(404, "Utilisateur introuvable")


def _get_owned_cart(db: Session, user_id: int, cart_id: int, active_only: bool = True) -> Cart:
    query = select(Cart).where(Cart.cart_id == cart_id, Cart.user_id == user_id)
    if active_only:
        query = query.where(Cart.status == "ACTIVE")
    cart = db.scalar(query)
    if cart is None:
        raise HTTPException(404, "Panier introuvable ou accès non autorisé")
    return cart


def _get_owned_cart_item(db: Session, cart_id: int, cart_item_id: int) -> CartItem:
    item = db.scalar(select(CartItem).where(
        CartItem.cart_id == cart_id, CartItem.cart_item_id == cart_item_id
    ))
    if item is None:
        raise HTTPException(404, "Article introuvable dans ce panier")
    return item


def _check_product(db: Session, product_id: int, quantity: int, lock: bool = False) -> Product:
    if quantity <= 0:
        raise HTTPException(400, "La quantité doit être supérieure à zéro")
    query = select(Product).where(Product.product_id == product_id)
    if lock:
        query = query.with_for_update(of=Product)
    product = db.scalar(query.execution_options(populate_existing=True))
    if product is None:
        raise HTTPException(404, "Produit introuvable")
    if not product.is_available:
        raise HTTPException(400, "Produit indisponible")
    if product.quantity < quantity:
        raise HTTPException(400, "Stock insuffisant")
    return product


def _commit_or_conflict(db: Session, message: str) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, message) from exc


def _get_or_create_active_cart(db: Session, user_id: int) -> Cart:
    cart = db.scalar(select(Cart).where(Cart.user_id == user_id, Cart.status == "ACTIVE"))
    if cart is None:
        cart = Cart(user_id=user_id, status="ACTIVE")
        db.add(cart)
        db.flush()
    return cart


def get_active_cart(db: Session, user_id: int) -> Cart:
    try:
        _lock_user(db, user_id)
        cart = _get_or_create_active_cart(db, user_id)
        db.commit()
        db.refresh(cart)
        return cart
    except Exception:
        db.rollback()
        raise


def get_cart(db: Session, user_id: int, cart_id: int) -> CartResponse:
    _get_owned_cart(db, user_id, cart_id, active_only=False)
    cart = db.scalar(
        select(Cart)
        .options(selectinload(Cart.items).selectinload(CartItem.product))
        .where(Cart.cart_id == cart_id, Cart.user_id == user_id)
        .execution_options(populate_existing=True)
    )
    if cart is None:
        raise HTTPException(404, "Panier introuvable")
    items = []
    unavailable_items = []
    total = Decimal("0.00")
    for cart_item in cart.items:
        product = cart_item.product
        reason = None
        if product is None:
            reason = "Produit supprimé"
        elif not product.is_available:
            reason = "Produit désactivé"
        elif product.quantity < cart_item.quantity:
            reason = "Stock insuffisant"
        if reason:
            unavailable_items.append(UnavailableCartItem(
                cart_item_id=cart_item.cart_item_id,
                product_id=cart_item.product_id,
                reason=reason,
            ))
            continue
        subtotal = product.price * cart_item.quantity
        items.append(CartItemResponse(
            cart_item_id=cart_item.cart_item_id,
            product_id=cart_item.product_id,
            product_name=product.product_name,
            quantity=cart_item.quantity,
            unit_price=product.price,
            subtotal=subtotal,
        ))
        total += subtotal
    return CartResponse(
        cart_id=cart.cart_id, user_id=cart.user_id, status=cart.status,
        created_at=cart.created_at, updated_at=cart.updated_at,
        items=items, unavailable_items=unavailable_items,
        has_unavailable_items=bool(unavailable_items), total=total,
    )


def add_item_to_cart(db: Session, user_id: int, product_id: int, quantity: int = 1) -> CartResponse:
    if quantity <= 0:
        raise HTTPException(400, "Quantité invalide")
    try:
        _lock_user(db, user_id)
        product = _check_product(db, product_id, quantity, lock=True)
        cart = _get_or_create_active_cart(db, user_id)
        item = db.scalar(select(CartItem).where(
            CartItem.cart_id == cart.cart_id, CartItem.product_id == product_id
        ))
        if item is not None:
            new_quantity = item.quantity + quantity
            if new_quantity > product.quantity:
                raise HTTPException(400, "Stock insuffisant")
            item.quantity = new_quantity
        else:
            db.add(CartItem(cart_id=cart.cart_id, product_id=product_id, quantity=quantity))
        cart.updated_at = _now()
        cart_id = cart.cart_id
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Conflit lors de l'ajout au panier") from exc
    except Exception:
        db.rollback()
        raise
    return get_cart(db, user_id, cart_id)


def remove_item_from_cart(db: Session, user_id: int, cart_id: int, cart_item_id: int) -> CartResponse:
    try:
        _lock_user(db, user_id)
        cart = _get_owned_cart(db, user_id, cart_id)
        item = _get_owned_cart_item(db, cart.cart_id, cart_item_id)
        db.delete(item)
        cart.updated_at = _now()
        _commit_or_conflict(db, "Impossible de supprimer cet article")
    except Exception:
        db.rollback()
        raise
    return get_cart(db, user_id, cart_id)


def update_cart_item(db: Session, user_id: int, cart_id: int, cart_item_id: int, quantity: int) -> CartResponse:
    if quantity <= 0:
        raise HTTPException(400, "La quantité doit être supérieure à zéro")
    try:
        _lock_user(db, user_id)
        cart = _get_owned_cart(db, user_id, cart_id)
        item = _get_owned_cart_item(db, cart.cart_id, cart_item_id)
        _check_product(db, item.product_id, quantity, lock=True)
        item.quantity = quantity
        cart.updated_at = _now()
        _commit_or_conflict(db, "Impossible de modifier la quantité")
    except Exception:
        db.rollback()
        raise
    return get_cart(db, user_id, cart_id)


def clear_cart(db: Session, user_id: int, cart_id: int) -> CartResponse:
    try:
        _lock_user(db, user_id)
        cart = _get_owned_cart(db, user_id, cart_id)
        db.execute(delete(CartItem).where(CartItem.cart_id == cart.cart_id))
        cart.updated_at = _now()
        _commit_or_conflict(db, "Impossible de vider le panier")
    except Exception:
        db.rollback()
        raise
    return get_cart(db, user_id, cart_id)


def get_cart_total(db: Session, user_id: int, cart_id: int) -> CartTotalResponse:
    cart = get_cart(db, user_id, cart_id)
    return CartTotalResponse(
        cart_id=cart.cart_id,
        total=cart.total,
        item_count=sum(item.quantity for item in cart.items),
    )
