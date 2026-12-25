# Regroupe les opérations de lecture et modification des catégories.
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.category import Category
from app.schemas.category_shema import CategoryCreation



# 1. CRÉER UNE CATÉGORIE
# Crée une catégorie après avoir vérifié son nom.
def create_category(
    db: Session,
    data: CategoryCreation
) -> Category:

    # Vérifier si la catégorie existe déjà
    # Prépare une requête de lecture des catégories.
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
    # Construit la nouvelle catégorie à enregistrer.
    category = Category(
        category_name=data.category_name,
        description=data.description
    )

    db.add(category)

    try:
        # Valide l'opération dans PostgreSQL.
        db.commit()
        db.refresh(category)

    except IntegrityError:
        # Annule les changements si PostgreSQL refuse l'opération.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de créer cette catégorie"
        )

    return category



# 2. AFFICHER TOUTES LES CATÉGORIES
# Lit les catégories dans l'ordre de leurs identifiants.
def get_categories(
    db: Session
) -> list[Category]:

    # Prépare une requête de lecture des catégories.
    statement = select(Category).order_by(
        Category.category_id
    )

    return list(db.scalars(statement).all())



# 3. AFFICHER UNE CATÉGORIE
# Recherche une catégorie et signale son absence.
def get_category(
    db: Session,
    category_id: int
) -> Category:

    # Recherche la catégorie à partir de sa clé primaire.
    category = db.get(Category, category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable"
        )

    return category



# 4. MODIFIER UNE CATÉGORIE
# Modifie les informations d'une catégorie existante.
def update_category(
    db: Session,
    category_id: int,
    data: CategoryCreation
) -> Category:

    # Charge la catégorie avant de la modifier ou de la supprimer.
    category = get_category(db, category_id)

    # Vérifier si le nouveau nom est déjà utilisé
    # Prépare une requête de lecture des catégories.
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
        # Valide l'opération dans PostgreSQL.
        db.commit()
        db.refresh(category)

    except IntegrityError:
        # Annule les changements si PostgreSQL refuse l'opération.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de modifier cette catégorie!"
        )
    return category



# 5. SUPPRIMER UNE CATÉGORIE
# Supprime une catégorie si elle peut être retirée.
def delete_category(
    db: Session,
    category_id: int
) -> None:

    # Charge la catégorie avant de la modifier ou de la supprimer.
    category = get_category(db, category_id)

    try:
        db.delete(category)
        # Valide l'opération dans PostgreSQL.
        db.commit()

    except IntegrityError:
        # Annule les changements si PostgreSQL refuse l'opération.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Impossible de supprimer cette catégorie "
                "car elle est utilisée!"
            )
        )