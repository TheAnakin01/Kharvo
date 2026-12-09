import xml.etree.ElementTree as ET
import csv
import random
import re

def redact(text):
    text = re.sub(r"\d{9,}", "#", text)
    text = re.sub(r"(bal\S*\s*(rs\.?|inr)?\s*)[\d,]+(\.\d+)?", r"\1#", text, flags=re.I)
    return text

root = ET.parse("data/raw/sms.xml").getroot()

with open("data/raw/bank_sms.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id", "text"])     
    rows = []
    for i, sms in enumerate(root.iter("sms")):
        body = sms.get("body")
        body = redact(body)
        if "debited" in body.lower() or "credited" in body.lower():
            rows.append([i, body])
    random.seed(42)
    sample = random.sample(rows, 100)
    writer.writerows(sample)
