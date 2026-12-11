import re

# Messages with these phrases are never real, completed transactions.
bad_words = [
    "otp", "one time password", "offer", "cashback", "apply now", "pre-approved", "sale",
    "will be debited", "has requested", "failed", "pending", "is due", "reward points",
    "balance as on", "balance in your a/c", "received for clearing",
]


def is_candidate(text):
    text = text.lower()
    if any(word in text for word in bad_words):
        return False
    elif not re.search(r"(rs\.?|inr|₹)\s?[\d,]+", text, re.I):
        return False
    else:
        return True
