from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

import app as app_module


@pytest.fixture(autouse=True)
def clear_conversation_sessions():
    app_module.conversation_sessions.clear()
    yield
    app_module.conversation_sessions.clear()


@pytest.fixture
def client():
    return TestClient(app_module.app)


def test_home_page_returns_html(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_static_stylesheet_is_available(client):
    response = client.get("/static/style.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]


def test_chat_rejects_empty_message(client):
    response = client.post("/api/chat", json={"message": "   "})

    assert response.status_code == 400
    assert response.json()["detail"] == "Message cannot be empty. Please enter a query."


def test_chat_returns_mocked_groq_reply(client, monkeypatch):
    groq_client = Mock()
    groq_client.chat.completions.create.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=" Hello! "))]
    )
    monkeypatch.setattr(app_module, "get_groq_client", lambda: groq_client)

    response = client.post(
        "/api/chat",
        json={"message": "Hi", "session_id": "test-session"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "reply": "Hello!",
        "session_id": "test-session",
        "model": "openai/gpt-oss-120b",
    }
    sent_messages = groq_client.chat.completions.create.call_args.kwargs["messages"]
    assert sent_messages[0] == {
        "role": "system",
        "content": app_module.SYSTEM_PROMPT,
    }
    assert sent_messages[1] == {"role": "user", "content": "Hi"}


def test_chat_reports_missing_groq_key_and_rolls_back_message(client, monkeypatch):
    def missing_api_key():
        raise ValueError("GROQ_API_KEY is missing")

    monkeypatch.setattr(app_module, "get_groq_client", missing_api_key)

    response = client.post(
        "/api/chat",
        json={"message": "Hi", "session_id": "missing-key-session"},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "GROQ_API_KEY is missing"
    assert app_module.conversation_sessions["missing-key-session"] == [
        {"role": "system", "content": app_module.SYSTEM_PROMPT}
    ]


def test_reset_clears_session_history(client):
    app_module.conversation_sessions["reset-session"] = [
        {"role": "system", "content": app_module.SYSTEM_PROMPT},
        {"role": "user", "content": "Old message"},
    ]

    response = client.post("/api/reset", json={"session_id": "reset-session"})

    assert response.status_code == 200
    assert response.json()["status"] == "cleared"
    assert app_module.conversation_sessions["reset-session"] == [
        {"role": "system", "content": app_module.SYSTEM_PROMPT}
    ]
