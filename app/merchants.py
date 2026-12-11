"""Turns messy merchant strings (mostly UPI IDs) into a clean name and a category."""
import re

from app.schema import Category

# (text to look for, clean name, category). First match wins. Grow this from your dev set.
ALIASES = [
    ("swiggy", "Swiggy", Category.food),
    ("zomato", "Zomato", Category.food),
    ("blinkit", "Blinkit", Category.groceries),
    ("zepto", "Zepto", Category.groceries),
    ("bigbasket", "BigBasket", Category.groceries),
    ("dmart", "DMart", Category.groceries),
    ("mmrda", "Mumbai Metro (MMRDA)", Category.transport),
    ("mmmocl", "Mumbai Metro One", Category.transport),
    ("iruts", "IRCTC UTS", Category.transport),
    ("irctc", "IRCTC", Category.transport),
    ("uber", "Uber", Category.transport),
    ("amazon", "Amazon", Category.shopping),
    ("flipkart", "Flipkart", Category.shopping),
    ("jiopay", "Jio", Category.bills),
    ("airtel", "Airtel", Category.bills),
    ("sms charges", "Bank", Category.bills),
    ("netflix", "Netflix", Category.fun),
    ("bookmyshow", "BookMyShow", Category.fun),
    ("jangalatreks", "Jangala Treks", Category.fun),
    ("jwccexhibition", "JWCC Exhibition", Category.fun),
    ("zerodha", "Zerodha", Category.transfer),
    ("indstocks", "Indstocks", Category.transfer),
    ("googlepay@", "Google Pay", Category.income),
    ("goog-payments@", "Google Pay", Category.income),
    ("salary", "Salary", Category.income),
]
# Shop QR codes: we know it's a shop, not which one.
SHOP_QR = ("paytmqr", "paytm-", "paytm.s", "q#@ybl", "gpay-", "bharatpe", "@idbi")
# Personal UPI handles (name@okaxis, number@ybl ...).
PERSON = re.compile(r"(@ok\w+|@ibl|@axl|@ybl|@upi|@fam|@nyes|@kotak811|@boi)$|\s", re.I)


def normalize(merchant_raw, payment_method, direction):
    if payment_method == "atm":
        return "ATM", Category.cash
    if not merchant_raw:
        return ("friend", Category.transfer) if payment_method == "netbanking" else (None, Category.other)
    low = merchant_raw.lower()
    for needle, clean, category in ALIASES:
        if needle in low:
            return clean, category
    if any(s in low for s in SHOP_QR):
        return "unknown shop", Category.other
    if PERSON.search(merchant_raw):
        return "friend", Category.transfer
    return merchant_raw, Category.other
