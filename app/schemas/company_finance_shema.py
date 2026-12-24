from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CompanyTransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    company_transaction_id: int = Field(gt=0)
    company_account_id: int = Field(gt=0)
    order_id: int | None = Field(default=None, gt=0)
    transaction_type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    description: str | None = None
    reference: str
    created_at: datetime


class CashOutCreation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    description: str = Field(min_length=1, max_length=255)


class CompanyBalanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    company_account_id: int = Field(gt=0)
    balance: Decimal
    updated_at: datetime


class CompanyTransactionHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    transactions: list[CompanyTransactionResponse]
    total_transactions: int = Field(ge=0)
    skip: int = Field(ge=0)
    limit: int = Field(ge=1, le=100)
