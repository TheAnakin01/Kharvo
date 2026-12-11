import pytest
from app.filters import is_candidate

OTPS = [
    "482913 is your OTP for login. Do not share.",
    "Use OTP 771204 to authorise Rs.499.00 at AMAZON. Valid 5 mins. Apna Bank",
    "903318 is the OTP for UPI PIN reset. Never share it. Apna Bank",
    "Your OTP for adding beneficiary is 615027. Apna Bank",
    "OTP 228190 for txn of INR 1,250.00 on card XX1111. Do not share.",
    "Dear user, 554021 is your OTP to verify your mobile number.",
    "Never share your OTP 130977 with anyone, not even bank staff.",
    "OTP for your Rs.2000.00 transfer is 889102. Valid for 3 mins.",
    "Your login OTP is 400716. If not you, call 1800-000-0000.",
    "One time password (OTP) 662310 for netbanking login. Apna Bank",
]
PROMOS = [
    "Pre-approved personal loan up to Rs.2,00,000! Apply now: apnabk.in/pl",
    "Get flat Rs.100 cashback on recharge above Rs.299. T&C apply.",
    "Lifetime free credit card with 5percent cashback. Apply now!",
    "Special offer: 20percent off on flights up to Rs.3000 with Apna Bank cards.",
    "Big Sale! Extra 10percent off up to Rs.1500 with Apna Bank cards.",
    "You are pre-approved for a car loan at 8.5%. Apply now.",
    "Festive offer: zero-cost EMI on purchases above Rs.5000.",
    "Earn Rs.500 cashback on your first UPI payment!",
    "Exclusive offer for you: home loan at lowest rates. Apply now.",
    "Win Rs.10,000 cashback this Diwali. Pay with Apna Bank UPI.",
]
REAL = [
    "Your a/c no. XX1111 is debited for Rs.150.00 on 05/12/2026 to VPA swiggy@axisbank. Apna Bank",
    "Your a/c no. XX1111 is credited for Rs.500.00 on 06/12/2026 from VPA friend@okaxis. Apna Bank",
    "INR 1,299.00 spent on Card XX5678 on 03-Dec-26 at AMAZON.",
    "Rs.2000.00 withdrawn at ATM on 10/12/2026 from a/c XX1111.",
    "Your a/c XX1111 is credited by Rs.40,000.00 on 01-12-26 by NEFT SALARY.",
]

@pytest.mark.parametrize("sms", OTPS)
def test_otp_rejected(sms):
    assert is_candidate(sms) is False

@pytest.mark.parametrize("sms", PROMOS)
def test_promo_rejected(sms):
    assert is_candidate(sms) is False

@pytest.mark.parametrize("sms", REAL)
def test_real_accepted(sms):
    assert is_candidate(sms) is True