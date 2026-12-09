from enum import Enum 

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