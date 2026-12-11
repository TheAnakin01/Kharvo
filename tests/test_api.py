from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from openpyxl import load_workbook

from app.main import app
from app.schema import TransactionRecord

client = TestClient(app)
SAMPLE = Path(__file__).parent.parent / "data" / "synthetic" / "sample_sms.txt"
UPI = ("Your a/c no. XXXXXXXX1111 is debited for Rs.150.00 on 05/12/2026 13:10:00 and credited to "
       "VPA swiggy@axisbank (UPI Ref no 1) Apna Bank")


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200


def test_parse():
    resp = client.post("/parse", json={"text": ""})
    assert resp.status_code == 422


def test_garbage_gives_422():
    assert client.post("/parse", json={"text": "   "}).status_code == 422
    assert client.post("/parse", json={"text": "x" * 1001}).status_code == 422
    assert client.post("/parse", json={"wrong": "field"}).status_code == 422


def test_rules_parse_without_llm():
    body = client.post("/parse", json={"text": UPI}).json()
    assert body["amount"] == "150.00" and body["merchant"] == "Swiggy" and body["source"] == "rules"


def test_llm_failure_gives_review_not_500():
    resp = client.post("/parse", json={"text": "Rs.100 debited"})
    assert resp.status_code == 200 and resp.json()["needs_review"] is True


def fake_timeout(text):
    raise TimeoutError("Groq is down")


def test_llm_timeout_gives_502(monkeypatch):
    monkeypatch.setattr("app.llm.llm_parse", fake_timeout)
    resp = client.post("/parse", json={"text": "Rs. 100 debited"})
    assert resp.status_code == 502


def test_llm_record_is_used(monkeypatch):
    fake = TransactionRecord(is_transaction=True, amount="100", direction="debit", source="llm")
    monkeypatch.setattr("app.llm.llm_parse", lambda text: fake)
    body = client.post("/parse", json={"text": "Rs. 100 debited via wallet"}).json()
    assert body["source"] == "llm" and body["needs_review"] is False


def test_batch_then_summary():
    texts = SAMPLE.read_text(encoding="utf-8").splitlines()
    assert client.post("/parse-batch", json={"texts": texts}).status_code == 200
    totals = client.get("/summary", params={"month": "2026-12"}).json()["totals"]
    food = next(t for t in totals if t["category"] == "Food & Dining")
    assert food["total"] == 150.0 and food["direction"] == "debit"


def test_batch_limits():
    assert client.post("/parse-batch", json={"texts": ["Rs.1 debited"] * 51}).status_code == 422
    assert client.post("/parse-batch", json={"texts": []}).status_code == 422


def test_summary_404_and_bad_month():
    assert client.get("/summary", params={"month": "2020-01"}).status_code == 404
    assert client.get("/summary", params={"month": "Jan"}).status_code == 422


def test_upload_returns_excel():
    resp = client.post("/upload", files={"file": ("sms.txt", SAMPLE.read_bytes(), "text/plain")})
    assert resp.status_code == 200
    wb = load_workbook(BytesIO(resp.content))
    assert wb.sheetnames == ["Transactions", "Monthly totals", "Needs review"]
    assert wb["Transactions"].max_row - 1 == 8      # 8 real transactions in the sample
    assert wb["Needs review"].max_row - 1 == 1      # the wallet SMS nobody could read


def test_upload_bad_files():
    assert client.post("/upload", files={"file": ("a.csv", b"x", "text/plain")}).status_code == 422
    assert client.post("/upload", files={"file": ("a.txt", b"  \n", "text/plain")}).status_code == 422


def test_rate_limit():
    codes = [client.get("/summary", params={"month": "2020-01"}).status_code for _ in range(31)]
    assert codes[-1] == 429


def test_upload_survives_llm_outage(monkeypatch):
    monkeypatch.setattr("app.llm.llm_parse", fake_timeout)
    resp = client.post("/upload", files={"file": ("sms.txt", SAMPLE.read_bytes(), "text/plain")})
    assert resp.status_code == 200
    assert load_workbook(BytesIO(resp.content))["Needs review"].max_row - 1 == 1
