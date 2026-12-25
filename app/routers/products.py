# Relie les adresses du catalogue au service des produits.
from typing import Annotated
from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from database.connection import get_db
from app.schemas.product_shema import ProductCreation,ProductResponse
from app.services import product_service
from app.routers.auth import get_current_user
from app.models.user import User
from fastapi import UploadFile, File
from pathlib import Path
from pathlib import Path
from uuid import uuid4


BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = BASE_DIR / "uploads" / "products"

# Configuration du routeur
router = APIRouter(
    prefix="/products",
    tags=["Products"],
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Enregistre l'image associée à un produit et renvoie son chemin.
def save_product_image(file: UploadFile) -> str:
    extension = Path(file.filename).suffix.lower()

    if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise HTTPException(
            status_code=400,
            detail="Format d'image non accepté",
        )

    filename = f"{uuid4()}{extension}"
    file_path = UPLOAD_DIR / filename

    with file_path.open("wb") as buffer:
        buffer.write(file.file.read())

    return f"/uploads/products/{filename}"

# Vérification des permissions ADMIN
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

# 1. POST /products/
# Crée un produit dans une catégorie existante.
@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_product(
    data: ProductCreation,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):

    return product_service.create_product(
        db=db,
        data=data,
    )

# 2. GET /products/
# Lit les produits du catalogue dans l'ordre de leurs identifiants.
@router.get(
    "/",
    response_model=list[ProductResponse],
)
def get_products(
    db: Annotated[Session, Depends(get_db)],
):

    return product_service.get_products(
        db=db,
    )

# 3. GET /products/{product_id}
# Recherche le produit demandé par son identifiant.
@router.get(
    "/{product_id}",
    response_model=ProductResponse,
)
def get_product(
    product_id: int,
    db: Annotated[Session, Depends(get_db)],
):

    return product_service.get_product(
        db=db,
        product_id=product_id,
    )

# 4. PUT /products/{product_id}
# Met à jour les champs d'un produit et vérifie sa catégorie.
@router.put(
    "/{product_id}",
    response_model=ProductResponse,
)
def update_product(
    product_id: int,
    data: ProductCreation,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):

    return product_service.update_product(
        db=db,
        product_id=product_id,
        data=data,
    )

# 5. DELETE /products/{product_id}
# Tente de supprimer un produit et signale les références qui l'empêchent.
@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_product(
    product_id: int,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):

    product_service.delete_product(
        db=db,
        product_id=product_id,
    )

    return None

# 6. Add photo
# Associe au produit l'image reçue par la route.
@router.post("/{product_id}/image")
def upload_product_image(
    product_id: int,
    file: Annotated[UploadFile, File()],
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    product = product_service.get_product(db, product_id)

    image_url = save_product_image(file)

    product.image_url = image_url
    db.commit()
    db.refresh(product)

    return {
        "message": "Image ajoutée avec succès",
        "image_url": product.image_url,
    }