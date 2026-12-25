from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from database.connection import get_db
from app.routers.auth import get_current_user
from app.models.user import User
from app.services import company_finance_service
from app.schemas.company_finance_shema import (
    CashOutCreation,
    CompanyBalanceResponse,
    CompanyTransactionHistoryResponse,
    CompanyTransactionResponse,
)

router = APIRouter(prefix="/company-finance", tags=["Company Finance"])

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


@router.get("/balance", response_model=CompanyBalanceResponse)
def get_balance(db: Db, admin: Admin):
    return company_finance_service.get_company_balance(db)


@router.get("/transactions", response_model=CompanyTransactionHistoryResponse)
def get_transactions(
    db: Db,
    admin: Admin,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
):
    return company_finance_service.get_company_transactions(
        db=db, skip=skip, limit=limit
    )


@router.post(
    "/cash-out",
    response_model=CompanyTransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_cash_out(data: CashOutCreation, db: Db, admin: Admin):
    return company_finance_service.cash_out(
        db=db, amount=data.amount, description=data.description
    )
