import re

def is_candidate(text):
    text = text.lower()
    bad_words = ["otp" , "offer" ,"cashback" ,"apply now" ,"pre-approved", "sale"]
    if any(word in text for word in bad_words):
        return False
    elif not re.search(r"(rs\.?|inr)\s?[\d,]+", text, re.I):
        return False
    else:
        return True