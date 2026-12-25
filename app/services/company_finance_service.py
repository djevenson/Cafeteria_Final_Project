"""Gestion du compte entreprise Cafeteria.

Les fonctions record_order_* participent à la transaction de order_service :
aucun commit ni rollback ici. L'appelant valide ou annule l'ensemble.
"""
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.company_account import CompanyAccount
from app.models.company_transaction import CompanyTransaction
from app.models.order import Order
from app.schemas.company_finance_shema import (
    CompanyTransactionResponse,
    CompanyTransactionHistoryResponse,
    CompanyBalanceResponse
)

ACCOUNT_ID = 1
MAX_BALANCE = Decimal("9999999999.99")


def _account(db: Session, lock: bool = False) -> CompanyAccount:
    statement = select(CompanyAccount).where(
        CompanyAccount.company_account_id == ACCOUNT_ID
    )
    if lock:
        statement = statement.with_for_update()
    account = db.scalar(statement.execution_options(populate_existing=True))
    if account is None:
        raise HTTPException(404, "Compte entreprise introuvable")
    return account


def _valid_amount(amount: Decimal) -> Decimal:
    if not isinstance(amount, Decimal) or not amount.is_finite() or amount <= 0:
        raise HTTPException(422, "Montant invalide")
    if amount.as_tuple().exponent < -2 or amount > MAX_BALANCE:
        raise HTTPException(422, "Montant hors limites NUMERIC(12,2)")
    return amount


def _create_entry(db: Session, account: CompanyAccount, order_id: int | None,
                  kind: str, amount: Decimal, before: Decimal,
                  after: Decimal, description: str | None = None) -> CompanyTransaction:
    entry = CompanyTransaction(
        company_account_id=account.company_account_id,
        order_id=order_id, transaction_type=kind,
        amount=amount, balance_before=before, balance_after=after,
        description=description,
        reference=f"{kind}-{uuid4().hex}",
    )
    db.add(entry)
    account.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.flush()  # Detecte les conflits sans commit.
    return entry


def get_company_balance(db: Session) -> CompanyBalanceResponse:
    return CompanyBalanceResponse.model_validate(_account(db))


def record_order_payment(db: Session, order_id: int,
                         amount: Decimal) -> CompanyTransaction:
    """Appeler dans la transaction de création de commande, avant son commit."""
    amount = _valid_amount(amount)
    account = _account(db, lock=True)
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(404, "Commande introuvable")
    if order.total != amount:
        raise HTTPException(409, "Montant différent du total de la commande")
    existing = db.scalar(select(CompanyTransaction.company_transaction_id).where(
        CompanyTransaction.order_id == order_id,
        CompanyTransaction.transaction_type == "ORDER_PAYMENT",
    ))
    if existing is not None:
        raise HTTPException(409, "Paiement entreprise déjà enregistré")
    before = account.balance
    after = before + amount
    if after > MAX_BALANCE:
        raise HTTPException(409, "Solde entreprise maximal dépassé")
    account.balance = after
    return _create_entry(db, account, order_id, "ORDER_PAYMENT", amount, before, after)


def record_order_refund(db: Session, order_id: int) -> CompanyTransaction:
    """Appeler dans la transaction d'annulation, avant son commit."""
    account = _account(db, lock=True)
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(404, "Commande introuvable")
    existing = db.scalar(select(CompanyTransaction.company_transaction_id).where(
        CompanyTransaction.order_id == order_id,
        CompanyTransaction.transaction_type == "REFUND",
    ))
    if existing is not None:
        raise HTTPException(409, "Remboursement entreprise déjà enregistré")
    payment = db.scalar(select(CompanyTransaction).where(
        CompanyTransaction.order_id == order_id,
        CompanyTransaction.transaction_type == "ORDER_PAYMENT",
    ))
    if payment is None:
        raise HTTPException(409, "Paiement entreprise introuvable")
    amount = payment.amount
    if account.balance < amount:
        raise HTTPException(400, "Solde entreprise insuffisant pour rembourser")
    before = account.balance
    after = before - amount
    account.balance = after
    return _create_entry(db, account, order_id, "REFUND", amount, before, after)


def cash_out(db: Session, amount: Decimal,
             description: str) -> CompanyTransactionResponse:
    amount = _valid_amount(amount)
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 255:
        raise HTTPException(422, "Description obligatoire (255 caractères maximum)")
    try:
        account = _account(db, lock=True)
        if account.balance < amount:
            raise HTTPException(400, "Solde entreprise insuffisant")
        before = account.balance
        after = before - amount
        account.balance = after
        entry = _create_entry(db, account, None, "CASH_OUT", amount,
                              before, after, description.strip())
        entry_id = entry.company_transaction_id
        db.commit()
        return CompanyTransactionResponse.model_validate(db.get(CompanyTransaction, entry_id))
    except Exception as exc:
        db.rollback()
        if isinstance(exc, IntegrityError):
            raise HTTPException(409, "Conflit de transaction entreprise") from exc
        if isinstance(exc, SQLAlchemyError):
            raise HTTPException(500, "Erreur de base de données") from exc
        raise

# HISTORIQUE DES TRANSACTIONS ENTREPRISE
def get_company_transactions(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> CompanyTransactionHistoryResponse:

    # 1. Valider la pagination
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="skip ne peut pas être négatif",
        )

    if not 1 <= limit <= 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="limit doit être compris entre 1 et 100",
        )

    # 2. Compter toutes les transactions
    count_statement = (
        select(func.count())
        .select_from(CompanyTransaction)
    )

    total_transactions = db.scalar(count_statement) or 0

    # 3. Récupérer les transactions avec pagination
    statement = (
        select(CompanyTransaction)
        .order_by(
            CompanyTransaction.created_at.desc(),
            CompanyTransaction.company_transaction_id.desc(),
        )
        .offset(skip)
        .limit(limit)
    )

    transactions = db.scalars(statement).all()

    # 4. Convertir les objets SQLAlchemy en schémas Pydantic
    transaction_responses = [
        CompanyTransactionResponse.model_validate(transaction)
        for transaction in transactions
    ]

    # 5. Retourner l'historique
    return CompanyTransactionHistoryResponse(
        transactions=transaction_responses,
        total_transactions=total_transactions,
        skip=skip,
        limit=limit,
    )