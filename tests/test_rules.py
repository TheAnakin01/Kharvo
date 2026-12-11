from datetime import date

from app.rules import run_rules

UPI = ("Your a/c no. XXXXXXXX1111 is credited for Rs.1,500.00 on 06/12/2026 18:20:00 and debited from "
       "VPA friend@okaxis (UPI Ref no #) Apna Bank")
SB = ("Your Ac No. SB/XXXXX111 has been debited by INR 25.00 On 30-SEP-2026. Your net available balance "
      "is INR #. particular- SMS CHARGES FOR THE MONTH Apna Bank")
IMPS = "Your a/c no. XX1111 is credited by Rs.2000.00 on 03-09-25 (IMPS Ref no #). Apna Bank"


def test_apna_upi():
    f = run_rules(UPI)
    assert (f["amount"], f["direction"], f["merchant_raw"], f["account_last4"]) == ("1,500.00", "credit", "friend@okaxis", "1111")
    assert f["date"] == date(2026, 12, 6) and f["payment_method"] == "upi"


def test_apna_sb():
    f = run_rules(SB)
    assert (f["amount"], f["direction"], f["date"]) == ("25.00", "debit", date(2026, 9, 30))
    assert f["merchant_raw"].startswith("SMS CHARGES")


def test_imps():
    f = run_rules(IMPS)
    assert (f["amount"], f["direction"], f["payment_method"], f["date"]) == ("2000.00", "credit", "netbanking", date(2025, 9, 3))


def test_unknown_format():
    assert run_rules("Paid Rs.350 to Chai Point via wallet") is None
