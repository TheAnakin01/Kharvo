from pydantic import ValidationError
from dotenv import load_dotenv
from groq import Groq
from app.schema import TransactionRecord
from app.schema import Source

load_dotenv()
client = Groq()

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
    for attempt in range(2):
        reply = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": sms},
                ]
        )
        text = reply.choices[0].message.content
        try:
            record = TransactionRecord.model_validate_json(text)
            record.source = Source.llm
            return record
        except ValueError: 
            pass
    return None