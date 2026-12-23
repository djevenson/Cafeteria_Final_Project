from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.category import Category
from app.schemas.category_shema import CategoryCreation



# 1. CRÉER UNE CATÉGORIE
def create_category(
    db: Session,
    data: CategoryCreation
) -> Category:

    # Vérifier si la catégorie existe déjà
    statement = select(Category).where(
        Category.category_name == data.category_name
    )

    existing_category = db.scalar(statement)

    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cette catégorie existe déjà"
        )

    # Créer la catégorie
    category = Category(
        category_name=data.category_name,
        description=data.description
    )

    db.add(category)

    try:
        db.commit()
        db.refresh(category)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de créer cette catégorie"
        )

    return category



# 2. AFFICHER TOUTES LES CATÉGORIES
def get_categories(
    db: Session
) -> list[Category]:

    statement = select(Category).order_by(
        Category.category_id
    )

    return list(db.scalars(statement).all())



# 3. AFFICHER UNE CATÉGORIE
def get_category(
    db: Session,
    category_id: int
) -> Category:

    category = db.get(Category, category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable"
        )

    return category



# 4. MODIFIER UNE CATÉGORIE
def update_category(
    db: Session,
    category_id: int,
    data: CategoryCreation
) -> Category:

    category = get_category(db, category_id)

    # Vérifier si le nouveau nom est déjà utilisé
    statement = select(Category).where(
        Category.category_name == data.category_name,
        Category.category_id != category_id
    )

    existing_category = db.scalar(statement)

    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ce nom de catégorie existe déjà"
        )

    # Modifier les informations
    category.category_name = data.category_name
    category.description = data.description

    try:
        db.commit()
        db.refresh(category)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de modifier cette catégorie!"
        )
    return category



# 5. SUPPRIMER UNE CATÉGORIE
def delete_category(
    db: Session,
    category_id: int
) -> None:

    category = get_category(db, category_id)

    try:
        db.delete(category)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Impossible de supprimer cette catégorie "
                "car elle est utilisée!"
            )
        )