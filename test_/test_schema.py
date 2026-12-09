from app.schema import TransactionRecord
from decimal import Decimal

def test_amount():
    rec = TransactionRecord(is_transaction=True, amount = Decimal("250.00"))
    assert rec.amount == Decimal("250.00")