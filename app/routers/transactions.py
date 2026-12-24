from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from database.connection import get_db
from app.routers.auth import get_current_user
from app.models.user import User
from app.services import transaction_service
from app.schemas.transaction_shema import TransactionRecharge, TransactionResponse, TransactionHistoryResponse

router = APIRouter(
    prefix="/transactions", 
    tags=["Transactions"]
    )

Db = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
Skip = Annotated[int, Query(ge=0)]
Limit = Annotated[int, Query(ge=1, le=100)]


def _admin(user: User) -> None:
    if user.account_type != "ADMIN":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Accès réservé aux administrateurs")


@router.post("/recharge", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def recharge(data: TransactionRecharge, db: Db, user: CurrentUser):
    _admin(user)
    return transaction_service.recharge_account(db, data.user_id, data.amount)


@router.get("/", response_model=TransactionHistoryResponse)
def all_transactions(db: Db, user: CurrentUser, skip: Skip = 0, limit: Limit = 100):
    _admin(user)
    return transaction_service.get_all_transactions(db, True, skip, limit)


@router.get("/my-transactions", response_model=TransactionHistoryResponse)
def my_transactions(db: Db, user: CurrentUser, skip: Skip = 0, limit: Limit = 100):
    return transaction_service.get_user_transactions(db, user.user_id, user.user_id,
                                                    user.account_type == "ADMIN", skip, limit)


@router.get("/user/{user_id}", response_model=TransactionHistoryResponse)
def user_transactions(user_id: int, db: Db, user: CurrentUser,
                    skip: Skip = 0, limit: Limit = 100):
    _admin(user)
    return transaction_service.get_user_transactions(db, user_id, user.user_id, True, skip, limit)


@router.get("/{transaction_id}", response_model=TransactionResponse)
def transaction_detail(transaction_id: int, db: Db, user: CurrentUser):
    return transaction_service.get_transaction(db, transaction_id, user.user_id,
                                            user.account_type == "ADMIN")
