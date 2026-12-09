from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200

def test_parse():
    resp = client.post("/parse", json= {"text": ""})
    assert resp.status_code == 422

def test_llm_failure_gives_502(monkeypatch):
    monkeypatch.setattr("app.main.llm_parse", lambda text: None)
    resp = client.post("/parse", json={"text": "Rs.100 debited"})
    assert resp.status_code == 502

def fake_timeout(text):
    raise TimeoutError("Groq is down")

def test_llm_timeout_gives_502(monkeypatch):
    monkeypatch.setattr("app.main.llm_parse", fake_timeout)
    resp = client.post("/parse", json = {"text": "Rs. 100 debited"})
    assert resp.status_code == 502