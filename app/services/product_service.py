# Regroupe les opérations de lecture et modification des produits.
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.category import Category
from app.schemas.product_shema import ProductCreation


# 1. CRÉER UN PRODUIT
# Crée un produit dans une catégorie existante.
def create_product(
    db: Session,
    data: ProductCreation
) -> Product:

    # Vérifier que la catégorie existe
    # Vérifie que la catégorie du produit existe.
    category = db.get(Category, data.category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable"
        )

    # Créer le produit
    # Construit le produit avec les informations reçues.
    product = Product(
        category_id=data.category_id,
        product_name=data.product_name,
        description=data.description,
        price=data.price,
        quantity=data.quantity,
        is_available=data.is_available,
    )

    db.add(product)

    try:
        # Valide l'opération dans PostgreSQL.
        db.commit()
        db.refresh(product)

    except IntegrityError:
        # Annule les changements si PostgreSQL refuse l'opération.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de créer le produit"
        )

    return product


# 2. AFFICHER TOUS LES PRODUITS
# Lit les produits du catalogue dans l'ordre de leurs identifiants.
def get_products(
    db: Session
) -> list[Product]:
    # Prépare la lecture du catalogue.
    statement = select(Product).order_by(
        Product.product_id
    )

    return list(db.scalars(statement).all())


# 3. AFFICHER UN PRODUIT
# Recherche le produit demandé par son identifiant.
def get_product(
    db: Session,
    product_id: int
) -> Product:

    # Recherche le produit par sa clé primaire.
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produit introuvable"
        )

    return product


# 4. MODIFIER UN PRODUIT
# Met à jour les champs d'un produit et vérifie sa catégorie.
def update_product(
    db: Session,
    product_id: int,
    data: ProductCreation
) -> Product:

    # Vérifier que le produit existe
    # Charge le produit avant de le modifier ou de le supprimer.
    product = get_product(db, product_id)

    # Vérifier que la catégorie existe
    # Vérifie que la catégorie du produit existe.
    category = db.get(Category, data.category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable"
        )

    # Modifier les informations
    product.category_id = data.category_id
    product.product_name = data.product_name
    product.description = data.description
    product.price = data.price
    product.quantity = data.quantity
    product.is_available = data.is_available

    try:
        # Valide l'opération dans PostgreSQL.
        db.commit()
        db.refresh(product)

    except IntegrityError:
        # Annule les changements si PostgreSQL refuse l'opération.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de modifier le produit"
        )

    return product


# 5. SUPPRIMER UN PRODUIT
# Tente de supprimer un produit et signale les références qui l'empêchent.
def delete_product(
    db: Session,
    product_id: int
) -> None:

    # Charge le produit avant de le modifier ou de le supprimer.
    product = get_product(db, product_id)

    try:
        db.delete(product)
        # Valide l'opération dans PostgreSQL.
        db.commit()

    except IntegrityError:
        # Annule les changements si PostgreSQL refuse l'opération.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de supprimer ce produit"
        )