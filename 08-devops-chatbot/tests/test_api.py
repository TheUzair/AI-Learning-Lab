import pytest
from fastapi.testclient import TestClient

from web_chatbot.chatbot.memory import load_history
from web_chatbot.main import app

client = TestClient(app)


def test_root_ok():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    assert "x-request-id" in res.headers


def test_health_ok_and_preserves_request_id():
    res = client.get("/health", headers={"X-Request-ID": "test-req-123"})
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}
    assert res.headers["x-request-id"] == "test-req-123"


def test_history_get_and_delete(tmp_path, monkeypatch):
    fake_file = tmp_path / "chat_history.json"
    monkeypatch.setattr("web_chatbot.chatbot.memory.FILE_PATH", fake_file)

    res = client.get("/history")
    assert res.status_code == 200
    assert res.json() == {"history": []}

    del_res = client.delete("/history")
    assert del_res.status_code == 200
    assert del_res.json() == {"status": "cleared", "history": []}


def test_history_corrupted_json_returns_empty_list(tmp_path, monkeypatch):
    fake_file = tmp_path / "chat_history.json"
    fake_file.write_text("{not valid json", encoding="utf-8")
    monkeypatch.setattr("web_chatbot.chatbot.memory.FILE_PATH", fake_file)

    assert load_history() == []
    res = client.get("/history")
    assert res.status_code == 200
    assert res.json() == {"history": []}


def test_chat_endpoint_mocked(monkeypatch):
    monkeypatch.setattr("web_chatbot.main.chatbot", lambda msg: f"Echo: {msg}")

    res = client.post("/chat", json={"message": "hello"})
    assert res.status_code == 200
    assert res.json() == {"response": "Echo: hello"}


def test_chat_invalid_payload_returns_422():
    res = client.post("/chat", json={})
    assert res.status_code == 422


def test_chat_missing_api_key_raises_value_error(monkeypatch):
    from web_chatbot.chatbot import llm_client

    monkeypatch.setattr(llm_client, "_client", None)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        llm_client.get_response([{"role": "user", "content": "hi"}])
