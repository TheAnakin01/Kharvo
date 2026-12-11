"""Runs every stage in order: filter -> rules -> LLM fallback -> verify -> normalize."""
from pydantic import ValidationError

from app import llm
from app.filters import is_candidate
from app.merchants import normalize
from app.rules import run_rules
from app.schema import Source, TransactionRecord
from app.verify import verify


def parse_message(text):
    """Turn one SMS into a TransactionRecord. Raises only if the LLM itself is unreachable."""
    text = text.strip()
    if not is_candidate(text):
        return TransactionRecord(is_transaction=False)

    fields = run_rules(text)
    if fields is not None:
        merchant, category = normalize(fields["merchant_raw"], fields["payment_method"], fields["direction"])
        try:
            record = TransactionRecord(
                is_transaction=True, amount=fields["amount"].replace(",", ""), direction=fields["direction"],
                merchant=merchant, category=category, payment_method=fields["payment_method"],
                date=fields["date"], account_last4=fields["account_last4"], source=Source.rules,
            )
        except ValidationError:
            record = None
    else:
        record = llm.llm_parse(text)  # may raise on network errors; the API turns that into 502
        if record is None:
            return TransactionRecord(is_transaction=False, source=Source.llm, needs_review=True)

    if record is None:
        return TransactionRecord(is_transaction=False, needs_review=True)
    if record.is_transaction and not verify(record.amount, record.direction and record.direction.value, text):
        record.needs_review = True  # money rule: flagged records are left out of summaries
    return record
