from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.category import Category
from app.schemas.product_shema import ProductCreation


# 1. CRÉER UN PRODUIT
def create_product(
    db: Session,
    data: ProductCreation
) -> Product:

    # Vérifier que la catégorie existe
    category = db.get(Category, data.category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable"
        )

    # Créer le produit
    product = Product(
        category_id=data.category_id,
        product_name=data.product_name,
        description=data.description,
        image_url=data.image_url,
        price=data.price,
        quantity=data.quantity,
        is_available=data.is_available,
    )

    db.add(product)

    try:
        db.commit()
        db.refresh(product)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de créer le produit"
        )

    return product


# 2. AFFICHER TOUS LES PRODUITS
def get_products(
    db: Session
) -> list[Product]:
    statement = select(Product).order_by(
        Product.product_id
    )

    return list(db.scalars(statement).all())


# 3. AFFICHER UN PRODUIT
def get_product(
    db: Session,
    product_id: int
) -> Product:

    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produit introuvable"
        )

    return product


# 4. MODIFIER UN PRODUIT
def update_product(
    db: Session,
    product_id: int,
    data: ProductCreation
) -> Product:

    # Vérifier que le produit existe
    product = get_product(db, product_id)

    # Vérifier que la catégorie existe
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
    product.image_url = data.image_url
    product.price = data.price
    product.quantity = data.quantity
    product.is_available = data.is_available

    try:
        db.commit()
        db.refresh(product)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de modifier le produit"
        )

    return product


# 5. SUPPRIMER UN PRODUIT
def delete_product(
    db: Session,
    product_id: int
) -> None:

    product = get_product(db, product_id)

    try:
        db.delete(product)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de supprimer ce produit"
        )