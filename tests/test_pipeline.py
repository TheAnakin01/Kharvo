from app import llm
from app.pipeline import parse_message
from app.schema import TransactionRecord

SHOP = ("Your a/c no. XXXXXXXX1111 is debited for Rs.40.00 on 09/12/2026 16:02:00 and credited to "
        "VPA paytmqr6abcde@ptys (UPI Ref no #) Apna Bank")


def test_filter_stops_otp_before_llm(monkeypatch):
    def boom(text):
        raise AssertionError("LLM must not see OTPs")
    monkeypatch.setattr(llm, "llm_parse", boom)
    assert parse_message("482913 is your OTP for Rs.500 payment").is_transaction is False


def test_shop_qr_is_unknown_shop():
    rec = parse_message(SHOP)
    assert rec.merchant == "unknown shop" and rec.category.value == "Other" and rec.source.value == "rules"


def test_llm_invented_amount_is_flagged(monkeypatch):
    fake = TransactionRecord(is_transaction=True, amount="999", direction="debit", source="llm")
    monkeypatch.setattr(llm, "llm_parse", lambda t: fake)
    rec = parse_message("Paid Rs.350 to Chai Point via wallet")
    assert rec.needs_review
