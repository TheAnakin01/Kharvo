from enum import Enum
from decimal import Decimal
from pydantic import BaseModel, Field
from datetime import date as Date


class Direction(str, Enum):
    debit = "debit"
    credit = "credit"


class Category(str, Enum):
    food = "Food & Dining"
    groceries = "Groceries"
    transport = "Transport"
    shopping = "Shopping"
    bills = "Bills & Utilities"
    rent = "Rent"
    fun = "Entertainment"
    health = "Health"
    education = "Education"
    transfer = "Transfers"
    cash = "Cash"
    income = "Income"
    other = "Other"


class PaymentMethod(str, Enum):
    upi = "upi"
    card = "card"
    netbanking = "netbanking"
    atm = "atm"
    other = "other"


class Source(str, Enum):
    rules = "rules"
    llm = "llm"


class TransactionRecord(BaseModel):
    is_transaction: bool
    amount: Decimal | None = None
    direction: Direction | None = None
    merchant: str | None = None
    category: Category = Category.other
    payment_method: PaymentMethod = PaymentMethod.other
    date: Date | None = None
    # Only ever the last 4 digits, never a full account number.
    account_last4: str | None = Field(default=None, pattern=r"^\d{4}$")
    source: Source = Source.rules
    needs_review: bool = False
