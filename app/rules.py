"""Regex parsers, one per bank SMS format. Each returns a dict of raw fields, or None.

Formats come from the dev set: Apna Bank UPI alerts are by far the most common,
then Apna Bank account (SB/) alerts, then IMPS credits.
"""
import re
from datetime import date, datetime

# Your a/c no. XXXXXXXX1111 is debited for Rs.150.00 on 05/12/2026 13:10:00 and credited to VPA swiggy@axisbank (UPI Ref no #)
APNA_UPI = re.compile(
    r"a/c no\. X*(?P<last4>\d{4}) is (?P<dir>debited|credited) for Rs\.(?P<amount>[\d,]+(?:\.\d{1,2})?) "
    r"on (?P<date>\d{2}/\d{2}/\d{4}).*?VPA (?P<vpa>.+?) \(UPI",
    re.I,
)
# Your Ac No. SB/XXXXX111 has been debited by INR 25.00 On 30-SEP-2026. ... particular- SMS CHARGES ...
APNA_SB = re.compile(
    r"Ac No\. SB/X*(?P<last3>\d{3}) has been (?P<dir>debited|credited) by INR (?P<amount>[\d,]+(?:\.\d{1,2})?) "
    r"On (?P<date>\d{2}-[A-Z]{3}-\d{4})\..*?particular- ?(?P<particular>.*?)(?: Apna Bank)?$",
    re.I,
)
# Your a/c no. XX1111 is credited by Rs.2000.00 on 03-09-25 (IMPS Ref no #).
IMPS = re.compile(
    r"a/c no\. X*(?P<last4>\d{4}) is (?P<dir>debited|credited) by Rs\.(?P<amount>[\d,]+(?:\.\d{1,2})?) "
    r"on (?P<date>\d{2}-\d{2}-\d{2}) \((?P<kind>IMPS|NEFT|RTGS)",
    re.I,
)


def _date(raw, fmt):
    try:
        return datetime.strptime(raw.title(), fmt).date()
    except ValueError:
        return None


def _direction(word):
    return "debit" if word.lower().startswith("debit") else "credit"


def parse_apna_upi(text):
    m = APNA_UPI.search(text)
    if not m:
        return None
    return dict(amount=m["amount"], direction=_direction(m["dir"]), merchant_raw=m["vpa"].strip(),
                date=_date(m["date"], "%d/%m/%Y"), account_last4=m["last4"], payment_method="upi")


def parse_apna_sb(text):
    m = APNA_SB.search(text)
    if not m:
        return None
    particular = m["particular"].strip()
    method = "netbanking" if re.match(r"(NEFT|IMPS|RTGS)", particular, re.I) else "other"
    return dict(amount=m["amount"], direction=_direction(m["dir"]), merchant_raw=particular,
                date=_date(m["date"], "%d-%b-%Y"), account_last4=None, payment_method=method)


def parse_imps(text):
    m = IMPS.search(text)
    if not m:
        return None
    return dict(amount=m["amount"], direction=_direction(m["dir"]), merchant_raw=None,
                date=_date(m["date"], "%d-%m-%y"), account_last4=m["last4"], payment_method="netbanking")


PARSERS = [parse_apna_upi, parse_apna_sb, parse_imps]


def run_rules(text):
    """Try each parser in order and return the first match, or None."""
    for parser in PARSERS:
        fields = parser(text)
        if fields:
            return fields
    return None
