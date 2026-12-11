"""The money rule: never trust an amount or direction that the SMS text does not support."""
import re
from decimal import Decimal, InvalidOperation

DEBIT_WORDS = re.compile(r"\b(debited|spent|sent|paid|withdrawn)\b", re.I)
CREDIT_WORDS = re.compile(r"\b(credited|received|refund(?:ed)?)\b", re.I)


def amount_in_text(amount, text):
    plain = text.replace(",", "")
    for found in re.findall(r"\d+(?:\.\d+)?", plain):
        try:
            if Decimal(found) == Decimal(amount):
                return True
        except InvalidOperation:
            continue
    return False


def direction_agrees(direction, text):
    if direction == "debit":
        return bool(DEBIT_WORDS.search(text))
    if direction == "credit":
        return bool(CREDIT_WORDS.search(text))
    return False


def verify(amount, direction, text):
    if amount is None or direction is None:
        return False
    return amount_in_text(amount, text) and direction_agrees(direction, text)
