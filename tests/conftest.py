import os

import pytest

os.environ.setdefault("GROQ_API_KEY", "test-key-not-real")


@pytest.fixture(autouse=True)
def isolate(monkeypatch, tmp_path):
    """Every test gets its own empty database and an LLM that never touches the network."""
    from app import db, llm, main
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(llm, "llm_parse", lambda text: None)
    main._hits.clear()
