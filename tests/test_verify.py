from app.verify import verify


def test_amount_must_be_in_text():
    assert verify("1500.00", "debit", "Rs.1,500.00 debited")
    assert not verify("999", "debit", "Rs.1,500.00 debited")


def test_direction_must_match_words():
    assert verify("100", "credit", "Rs.100 credited to you")
    assert not verify("100", "credit", "Rs.100 debited from you")


def test_missing_values_fail():
    assert not verify(None, "debit", "Rs.100 debited")
