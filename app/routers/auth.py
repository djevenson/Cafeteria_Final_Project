from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.connection import SessionLocal

from models.user import User

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token,
)

from app.schemas.auth_shema import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
)


# ==========================================
# Configuration du routeur
# ==========================================

router = APIRouter(
    tags=["Authentication"]
)

security = HTTPBearer(auto_error=False)


# ==========================================
# Dépendance : connexion à la base
# ==========================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# ==========================================
# Dépendance : utilisateur connecté
# ==========================================

def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(security)
    ],
    db: Annotated[Session, Depends(get_db)]
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentification invalide",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_exception

    if credentials.scheme.lower() != "bearer":
        raise credentials_exception

    token = credentials.credentials

    user_id = verify_access_token(token)

    if user_id is None:
        raise credentials_exception

    user = db.get(User, user_id)

    if user is None or not user.is_active:
        raise credentials_exception

    return user


# ==========================================
# POST /register
# ==========================================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    data: UserRegister,
    db: Annotated[Session, Depends(get_db)]
):

    # Vérifier si le nom d'utilisateur existe
    statement = select(User).where(
        User.username == data.username
    )

    existing_user = db.scalar(statement)

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ce nom d'utilisateur existe déjà"
        )

    # Hacher le mot de passe
    hashed_password = hash_password(
        data.password
    )

    # Créer l'utilisateur
    new_user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        username=data.username,
        password_hash=hashed_password,
        account_type="CLIENT",
        is_active=True,
    )

    db.add(new_user)

    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de créer ce compte : nom d'utilisateur déjà utilisé"
        )

    db.refresh(new_user)

    return new_user


# ==========================================
# POST /login
# ==========================================

@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: UserLogin,
    db: Annotated[Session, Depends(get_db)]
):

    statement = select(User).where(
        User.username == data.username
    )

    user = db.scalar(statement)

    # Vérifier les identifiants
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants incorrects",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not verify_password(
        data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants incorrects",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Vérifier si le compte est actif
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte désactivé"
        )

    # Créer le token JWT
    access_token = create_access_token(
        user_id=user.user_id
    )

    return TokenResponse(
        access_token=access_token
    )


# ==========================================
# GET /me
# ==========================================

@router.get(
    "/me",
    response_model=UserResponse
)
def read_current_user(
    current_user: Annotated[
        User,
        Depends(get_current_user)
    ]
):

    return current_user