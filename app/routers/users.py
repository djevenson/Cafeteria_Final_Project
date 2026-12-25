from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database.connection import get_db
from app.routers.auth import get_current_user
from app.models.user import User
from app.schemas.auth_shema import UserResponse, UserListResponse, UsersResponse

router = APIRouter(prefix="/users", tags=["Users"])
Db = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


def require_admin(current_user: CurrentUser) -> User:
    if current_user.account_type != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès réservé aux administrateurs",
        )
    return current_user


Admin = Annotated[User, Depends(require_admin)]
UserId = Annotated[int, Path(gt=0)]


def _set_client_active(db: Session, user_id: int, active: bool) -> User:
    try:
        user = db.scalar(
            select(User).where(User.user_id == user_id).with_for_update()
        )
        if user is None:
            raise HTTPException(status_code=404, detail="Utilisateur introuvable")
        if user.account_type != "CLIENT":
            raise HTTPException(status_code=400, detail="Seuls les comptes CLIENT peuvent être modifiés")
        user.is_active = active
        db.commit()
        db.refresh(user)
        return user
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Erreur lors de la mise à jour du compte") from exc


@router.get("/", response_model=UsersResponse,)
def get_users(db: Db,admin: Admin,):
    statement = (select(User).where(User.account_type == "CLIENT").order_by(User.user_id))
    users = db.scalars(statement).all()
    return UsersResponse(users=users,total_users=len(users),)

@router.patch("/{user_id}/activate", response_model=UserResponse)
def activate_user(user_id: UserId, db: Db, admin: Admin):
    return _set_client_active(db, user_id, True)


@router.patch("/{user_id}/deactivate", response_model=UserResponse)
def deactivate_user(user_id: UserId, db: Db, admin: Admin):
    return _set_client_active(db, user_id, False)
