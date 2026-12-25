# Contient les règles de panier, commande, solde et rapports.
"""Opérations de la cafétéria partagées par les routes et la CLI."""
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import User, Product, Cart, CartItem, Order, OrderItem, Transaction

MAX_MONEY = Decimal("9999999999.99")  # Limite de NUMERIC(12, 2).


# Recherche le panier actif du client et le crée si nécessaire.
def active_cart(db: Session, user_id: int) -> Cart:
    # Le verrou du compte sérialise les modifications de son panier.
    # Verrouille le compte pendant la modification de son panier.
    db.execute(select(User.user_id).where(User.user_id == user_id).with_for_update())
    # Recherche le panier actif du compte.
    cart = db.scalar(select(Cart).where(Cart.user_id == user_id, Cart.status == "ACTIVE").with_for_update())
    # Crée un panier si le client n'en possède pas encore.
    if cart is None:
        cart = Cart(user_id=user_id, status="ACTIVE")
        db.add(cart)
        # Envoie les changements en attente à PostgreSQL avant de poursuivre.
        db.flush()
    return cart


# Prépare les lignes et le total du panier à partir des prix courants.
def cart_details(db: Session, cart: Cart) -> dict:
    # Joint les lignes du panier aux produits pour lire leurs prix.
    rows = db.execute(
        select(CartItem, Product).join(Product, Product.product_id == CartItem.product_id)
        .where(CartItem.cart_id == cart.cart_id).order_by(CartItem.cart_item_id)
    ).all()
    # Transforme les lignes SQL en informations faciles à afficher.
    items = [{"product_id": p.product_id, "name": p.product_name, "quantity": i.quantity,
              "unit_price": p.price, "subtotal": p.price * i.quantity} for i, p in rows]
    return {"cart_id": cart.cart_id, "status": cart.status, "items": items,
            "total": sum((i["subtotal"] for i in items), Decimal("0.00"))}


# Renvoie le panier actif et termine la session de lecture.
def read_cart(db: Session, user_id: int) -> dict:
    # Récupère le panier actif avant de le lire ou de le modifier.
    cart = active_cart(db, user_id)
    result = cart_details(db, cart)
    # Valide les changements de la session dans PostgreSQL.
    db.commit()
    return result


# Ajoute, modifie ou retire une ligne du panier selon la quantité.
def set_cart_item(db: Session, user_id: int, product_id: int, quantity: int) -> dict:
    # Récupère le panier actif avant de le lire ou de le modifier.
    cart = active_cart(db, user_id)
    # Vérifie le produit et son stock avant de modifier le panier.
    product = db.get(Product, product_id)
    if quantity > 0 and (not product or not product.is_available):
        raise HTTPException(404, "Produit indisponible")
    if quantity > 0 and quantity > product.quantity:
        raise HTTPException(409, "Stock insuffisant")
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.cart_id,
                                             CartItem.product_id == product_id))
    # Une quantité nulle retire la ligne du panier.
    if quantity == 0:
        if item:
            db.delete(item)
    elif item:
        item.quantity = quantity
    else:
        db.add(CartItem(cart_id=cart.cart_id, product_id=product_id, quantity=quantity))
    # Envoie les changements en attente à PostgreSQL avant de poursuivre.
    db.flush()
    result = cart_details(db, cart)
    # Valide les changements de la session dans PostgreSQL.
    db.commit()
    return result


# Valide le panier, réserve le stock et enregistre le débit simulé.
def checkout(db: Session, user_id: int) -> dict:
    # Une seule validation couvre le stock, le solde, la commande et le débit.
    # Verrouille le compte pour lire son solde courant.
    user = db.scalar(select(User).where(User.user_id == user_id).with_for_update())
    if not user:
        raise HTTPException(404, "Utilisateur introuvable")
    # Recherche le panier actif du compte.
    cart = db.scalar(select(Cart).where(Cart.user_id == user_id, Cart.status == "ACTIVE").with_for_update())
    if not cart:
        raise HTTPException(409, "Panier vide")
    # Charge les articles du panier à valider.
    items = list(db.scalars(select(CartItem).where(CartItem.cart_id == cart.cart_id)))
    if not items:
        raise HTTPException(409, "Panier vide")
    # Trie les identifiants pour verrouiller les produits dans un ordre stable.
    ids = sorted(i.product_id for i in items)
    # Verrouille les produits afin de vérifier le stock disponible.
    products = list(db.scalars(select(Product).where(Product.product_id.in_(ids))
                               .order_by(Product.product_id).with_for_update()))
    # Indexe les produits par identifiant pour les retrouver rapidement.
    by_id = {p.product_id: p for p in products}
    # Calcule le montant avec Decimal pour conserver les centimes.
    total = Decimal("0.00")
    for item in items:
        product = by_id.get(item.product_id)
        if not product or not product.is_available or product.quantity < item.quantity:
            raise HTTPException(409, "Stock insuffisant ou produit indisponible")
        total += product.price * item.quantity
    if total > MAX_MONEY:
        raise HTTPException(409, "Le total dépasse le montant maximal autorisé")
    # Refuse une commande si le solde simulé est insuffisant.
    if user.balance < total:
        raise HTTPException(409, "Solde simulé insuffisant")
    # Prépare la commande avec le total vérifié.
    order = Order(user_id=user_id, cart_id=cart.cart_id, total=total, status="PENDING")
    db.add(order)
    # Envoie les changements en attente à PostgreSQL avant de poursuivre.
    db.flush()
    for item in items:
        product = by_id[item.product_id]
        # Copie le nom et le prix dans l'historique de la commande.
        db.add(OrderItem(order_id=order.order_id, product_id=product.product_id,
                         product_name=product.product_name, unit_price=product.price,
                         quantity=item.quantity, subtotal=product.price * item.quantity))
        # Retire les unités commandées du stock courant.
        product.quantity -= item.quantity
    # Conserve le solde précédent pour calculer le mouvement.
    before = user.balance
    user.balance = before - total
    # Marque le panier comme déjà converti en commande.
    cart.status = "CHECKED_OUT"
    # Une commande gratuite ne crée pas de mouvement de montant nul.
    # Une commande gratuite n'a pas besoin de mouvement de débit.
    if total > 0:
        db.add(Transaction(user_id=user_id, order_id=order.order_id, transaction_type="DEBIT",
                           amount=total, balance_before=before, balance_after=user.balance,
                           status="SUCCESS", reference=str(uuid4())))
    # Valide les changements de la session dans PostgreSQL.
    db.commit()
    return {"order_id": order.order_id, "total": total, "status": order.status,
            "balance": user.balance, "payment": "solde simulé"}


# Ajoute un crédit simulé au compte et garde une trace du mouvement.
def credit_balance(db: Session, user_id: int, amount: Decimal) -> dict:
    # Verrouille le compte pour lire son solde courant.
    user = db.scalar(select(User).where(User.user_id == user_id).with_for_update())
    if not user:
        raise HTTPException(404, "Utilisateur introuvable")
    # Conserve le solde précédent pour calculer le mouvement.
    before = user.balance
    if before + amount > MAX_MONEY:
        raise HTTPException(409, "Le solde dépasserait le montant maximal autorisé")
    user.balance = before + amount
    db.add(Transaction(user_id=user_id, transaction_type="CREDIT", amount=amount,
                       balance_before=before, balance_after=user.balance,
                       status="SUCCESS", reference=str(uuid4())))
    # Valide les changements de la session dans PostgreSQL.
    db.commit()
    return {"user_id": user_id, "balance": user.balance}


# Prépare les informations et les lignes historiques d'une commande.
def order_details(db: Session, order: Order) -> dict:
    items = db.execute(select(OrderItem).where(OrderItem.order_id == order.order_id)).scalars()
    return {"order_id": order.order_id, "user_id": order.user_id, "status": order.status,
            "total": order.total, "created_at": order.created_at,
            "items": [{"name": i.product_name, "quantity": i.quantity,
                       "unit_price": i.unit_price, "subtotal": i.subtotal} for i in items]}


# Liste les commandes, éventuellement limitées à un utilisateur.
def list_orders(db: Session, user_id: int | None = None) -> list[dict]:
    # Prépare la liste des commandes, des plus récentes aux plus anciennes.
    query = select(Order).order_by(Order.created_at.desc(), Order.order_id.desc())
    if user_id is not None:
        query = query.where(Order.user_id == user_id)
    return [order_details(db, order) for order in db.scalars(query)]


# Fait avancer une commande vers son prochain état autorisé.
def advance_order(db: Session, order_id: int, status: str) -> dict:
    order = db.scalar(select(Order).where(Order.order_id == order_id).with_for_update())
    if not order:
        raise HTTPException(404, "Commande introuvable")
    # Définit le prochain état possible pour chaque étape.
    next_status = {"PENDING": "CONFIRMED", "CONFIRMED": "PREPARING",
                   "PREPARING": "READY", "READY": "COMPLETED"}
    if next_status.get(order.status) != status:
        raise HTTPException(409, "Transition de statut non autorisée")
    order.status = status
    result = order_details(db, order)
    # Valide les changements de la session dans PostgreSQL.
    db.commit()
    return result


# Liste les mouvements de solde pour le compte demandé ou pour tous.
def transactions(db: Session, user_id: int | None = None) -> list[dict]:
    # Prépare la lecture des mouvements dans l'ordre chronologique inverse.
    query = select(Transaction).order_by(Transaction.created_at.desc())
    if user_id is not None:
        query = query.where(Transaction.user_id == user_id)
    return [{"transaction_id": t.transaction_id, "type": t.transaction_type,
             "amount": t.amount, "status": t.status, "order_id": t.order_id,
             "created_at": t.created_at} for t in db.scalars(query)]


# Calcule les totaux par jour et les produits les plus commandés.
def report(db: Session) -> dict:
    # Regroupe les montants et le nombre de commandes par date.
    daily = db.execute(select(func.date(Order.created_at), func.count(Order.order_id),
                              func.sum(Order.total)).where(Order.status != "CANCELLED")
                       .group_by(func.date(Order.created_at)).order_by(func.date(Order.created_at).desc())).all()
    # Classe les produits selon les quantités commandées.
    popular = db.execute(select(OrderItem.product_name, func.sum(OrderItem.quantity).label("quantity"))
                         .join(Order, Order.order_id == OrderItem.order_id)
                         .where(Order.status != "CANCELLED")
                         .group_by(OrderItem.product_name).order_by(func.sum(OrderItem.quantity).desc())
                         .limit(10)).all()
    return {"daily": [{"day": d, "orders": n, "total": t} for d, n, t in daily],
            "popular": [{"name": n, "quantity": q} for n, q in popular]}

