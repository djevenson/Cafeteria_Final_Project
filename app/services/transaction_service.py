"""Transactions V1 : recharges et consultation, sans refaire les achats Orders."""
from decimal import Decimal
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.transaction import Transaction
from app.schemas.transaction_shema import TransactionResponse, TransactionHistoryResponse


def _response(row: Transaction) -> TransactionResponse:
    return TransactionResponse.model_validate(row)


def _pagination(skip: int, limit: int) -> None:
    if skip < 0 or not 1 <= limit <= 100:
        raise HTTPException(422, "Pagination invalide")


def _history(db: Session, conditions: list, skip: int, limit: int) -> TransactionHistoryResponse:
    _pagination(skip, limit)
    total = db.scalar(select(func.count()).select_from(Transaction).where(*conditions)) or 0
    rows = db.scalars(
        select(Transaction).where(*conditions)
        .order_by(Transaction.created_at.desc(), Transaction.transaction_id.desc())
        .offset(skip).limit(limit)
    ).all()
    return TransactionHistoryResponse(
        transactions=[_response(row) for row in rows],
        total_transactions=total, skip=skip, limit=limit,
    )


def recharge_account(db: Session, user_id: int, amount: Decimal) -> TransactionResponse:
    if not isinstance(amount, Decimal) or not amount.is_finite() or amount <= 0:
        raise HTTPException(422, "Montant de recharge invalide")
    if amount.as_tuple().exponent < -2 or amount >= Decimal("10000000000"):
        raise HTTPException(422, "Montant hors limites NUMERIC(12,2)")
    try:
        user = db.scalar(select(User).where(User.user_id == user_id).with_for_update())
        if user is None:
            raise HTTPException(404, "Utilisateur introuvable")
        if not user.is_active:
            raise HTTPException(400, "Compte désactivé")
        before = user.balance
        after = before + amount
        if after > Decimal("9999999999.99"):
            raise HTTPException(400, "Solde maximal dépassé")
        user.balance = after
        row = Transaction(
            user_id=user_id, order_id=None, transaction_type="CREDIT",
            amount=amount, balance_before=before, balance_after=after,
            status="SUCCESS", reference=f"CREDIT-{uuid4().hex}",
        )
        db.add(row)
        db.flush()
        transaction_id = row.transaction_id
        db.commit()
        return _response(db.get(Transaction, transaction_id))
    except Exception as exc:
        db.rollback()
        if isinstance(exc, IntegrityError):
            raise HTTPException(409, "Conflit lors de la recharge") from exc
        if isinstance(exc, SQLAlchemyError):
            raise HTTPException(500, "Erreur de base de données") from exc
        raise


def get_transaction(db: Session, transaction_id: int, requester_id: int,
                    is_admin: bool = False) -> TransactionResponse:
    row = db.get(Transaction, transaction_id)
    if row is None:
        raise HTTPException(404, "Transaction introuvable")
    if not is_admin and row.user_id != requester_id:
        raise HTTPException(403, "Accès interdit")
    return _response(row)


def get_user_transactions(db: Session, user_id: int, requester_id: int,
                          is_admin: bool = False, skip: int = 0,
                          limit: int = 100) -> TransactionHistoryResponse:
    if not is_admin and user_id != requester_id:
        raise HTTPException(403, "Accès interdit")
    if db.get(User, user_id) is None:
        raise HTTPException(404, "Utilisateur introuvable")
    return _history(db, [Transaction.user_id == user_id], skip, limit)


def get_all_transactions(db: Session, is_admin: bool, skip: int = 0,
                         limit: int = 100) -> TransactionHistoryResponse:
    if not is_admin:
        raise HTTPException(403, "Accès réservé aux administrateurs")
    return _history(db, [], skip, limit)
