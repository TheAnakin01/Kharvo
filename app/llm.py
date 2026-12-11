import os
import re

from pydantic import ValidationError
from dotenv import load_dotenv
from groq import Groq
from app.schema import TransactionRecord
from app.schema import Source

load_dotenv()
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
_client = None
# Counters for the eval report (calls and tokens used).
usage = {"calls": 0, "tokens": 0}


def get_client():
    """Create the Groq client on first use, so tests and imports work without a key."""
    global _client
    if _client is None:
        _client = Groq()
    return _client

SYSTEM_PROMPT = """You read one Indian bank or UPI SMS and extract the transaction.
Reply with ONLY a JSON object. No other text.

Fields:
- is_transaction: true or false (false for OTPs, offers, balance alerts)
- amount: number, exactly as written in the SMS
- direction: "debit" or "credit"
- merchant: who was paid or who paid, or null
- category: one of "Food & Dining", "Groceries", "Transport", "Shopping",
  "Bills & Utilities", "Rent", "Entertainment", "Health", "Education",
  "Transfers", "Cash", "Income", "Other"
- payment_method: one of "upi", "card", "netbanking", "atm", "other"
- date: "YYYY-MM-DD" or null

Examples:
SMS: Your a/c no. XXXXXXXX1111 is debited for Rs.150.00 on 05/12/2026 13:10:00 and credited to VPA swiggy@axisbank (UPI Ref no 100000000001) Demo Bank
JSON: {"is_transaction": true, "amount": 150.00, "direction": "debit", "merchant": "Swiggy", "category": "Food & Dining", "payment_method": "upi", "date": "2026-12-05"}

SMS: Your a/c no. XXXXXXXX1111 is credited for Rs.500.00 on 06/12/2026 18:20:00 and debited from VPA rohan.m@okbank (UPI Ref no 100000000002) Demo Bank
JSON: {"is_transaction": true, "amount": 500.00, "direction": "credit", "merchant": "rohan.m", "category": "Transfers", "payment_method": "upi", "date": "2026-12-06"}

SMS: 482913 is your OTP for login. Do not share it with anyone. Demo Bank
JSON: {"is_transaction": false, "amount": null, "direction": null, "merchant": null, "category": "Other", "payment_method": "other", "date": null}
"""

def llm_parse(sms):
    """Ask the LLM to read one SMS. Retries once; returns None after two bad replies."""
    for attempt in range(2):
        reply = get_client().chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": sms},
            ],
            timeout=20,
        )
        usage["calls"] += 1
        if reply.usage:
            usage["tokens"] += reply.usage.total_tokens
        text = reply.choices[0].message.content or ""
        text = re.sub(r"^```(?:json)?|```$", "", text.strip()).strip()  # drop ``` fences if any
        try:
            record = TransactionRecord.model_validate_json(text)
            record.source = Source.llm
            return record
        except ValidationError:
            pass
    return None
