
import pytest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.llm.ollama_client import OLLAMA_MODEL


@pytest.fixture
def client():
    return TestClient(app)


@patch("app.api.chat.answer_question")
def test_chat_success(mock_answer, client):

    mock_answer.return_value = {
        "answer": "Employees receive 20 days of annual leave.",
        "sources": ["hr_policy.txt"],
    }

    response = client.post(
        "/api/v1/chat",
        json={
            "question": "How many annual leave days do employees receive?",
            "top_k": 3,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == "Employees receive 20 days of annual leave."
    assert data["sources"] == ["hr_policy.txt"]
    assert data["model"] == OLLAMA_MODEL
    assert data["request_id"]

    mock_answer.assert_called_once()


def test_chat_empty_question(client):

    response = client.post(
        "/api/v1/chat",
        json={"question": ""},
    )

    assert response.status_code == 422


def test_chat_missing_question(client):

    response = client.post(
        "/api/v1/chat",
        json={},
    )

    assert response.status_code == 422


def test_chat_invalid_top_k_zero(client):

    response = client.post(
        "/api/v1/chat",
        json={
            "question": "Tell me about annual leave.",
            "top_k": 0,
        },
    )

    assert response.status_code == 422


def test_chat_invalid_top_k_above_limit(client):

    response = client.post(
        "/api/v1/chat",
        json={
            "question": "Tell me about annual leave.",
            "top_k": 15,
        },
    )

    assert response.status_code == 422


@patch("app.api.chat.answer_question")
def test_chat_default_top_k(mock_answer, client):

    mock_answer.return_value = {
        "answer": "Employees receive 20 days of annual leave.",
        "sources": ["hr_policy.txt"],
    }

    response = client.post(
        "/api/v1/chat",
        json={
            "question": "How many annual leave days do employees receive?",
        },
    )

    assert response.status_code == 200

    mock_answer.assert_called_once()

    assert mock_answer.call_args.kwargs["top_k"] == 3
