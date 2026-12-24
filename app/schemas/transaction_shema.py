from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

class TransactionRecharge(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    transaction_id: int
    user_id: int
    order_id: int | None
    transaction_type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    status: str
    reference: str
    created_at: datetime

class TransactionHistoryResponse(BaseModel):
    transactions: list[TransactionResponse]
    total_transactions: int = Field(ge=0)
    skip: int = Field(ge=0)
    limit: int = Field(ge=1)
