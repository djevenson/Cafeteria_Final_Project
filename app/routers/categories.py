# Relie les adresses de catégories au service correspondant.
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session
from database.connection import get_db
from app.schemas.category_shema import CategoryCreation, CategoryResponse
from app.services import category_service
from app.routers.auth import get_current_user
from app.models.user import User



# Configuration du routeur
router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
)



# Vérifier les permissions ADMIN
def require_admin(
    current_user: Annotated[
        User,
        Depends(get_current_user)
    ]
) -> User:

    if current_user.account_type != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès réservé aux administrateurs",
        )

    return current_user



# 1. POST /categories/
# Crée une catégorie après avoir vérifié son nom.
@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    data: CategoryCreation,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):

    return category_service.create_category(
        db=db,
        data=data,
    )



# 2. GET /categories/
# Lit les catégories dans l'ordre de leurs identifiants.
@router.get(
    "/",
    response_model=list[CategoryResponse],
)
def get_categories(
    db: Annotated[Session, Depends(get_db)],
):

    return category_service.get_categories(
        db=db,
    )



# 3. GET /categories/{category_id}
# Recherche une catégorie et signale son absence.
@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
)
def get_category(
    category_id: int,
    db: Annotated[Session, Depends(get_db)],
):

    return category_service.get_category(
        db=db,
        category_id=category_id,
    )



# 4. PUT /categories/{category_id}
# Modifie les informations d'une catégorie existante.
@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
)
def update_category(
    category_id: int,
    data: CategoryCreation,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):

    return category_service.update_category(
        db=db,
        category_id=category_id,
        data=data,
    )



# 5. DELETE /categories/{category_id}
# Supprime une catégorie si elle peut être retirée.
@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_category(
    category_id: int,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):

    category_service.delete_category(
        db=db,
        category_id=category_id,
    )

    return None