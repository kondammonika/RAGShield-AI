
import pytest
from unittest.mock import Mock

from app.rag.embeddings import generate_embeddings


def test_generate_embeddings(monkeypatch):

    fake_vectors = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]

    fake_response = Mock()
    fake_response.json.return_value = {
        "embeddings": fake_vectors
    }

    monkeypatch.setattr(
        "app.rag.embeddings.requests.post",
        lambda *args, **kwargs: fake_response
    )

    texts = [
        "Annual leave is 20 days.",
        "Travel reimbursement is 25000."
    ]

    vectors = generate_embeddings(texts)

    assert len(vectors) == 2
    assert len(vectors[0]) == 3
    assert vectors == fake_vectors


def test_generate_embeddings_with_empty_list():

    vectors = generate_embeddings([])

    assert vectors == []


def test_generate_embeddings_with_empty_text():

    with pytest.raises(ValueError):
        generate_embeddings([""])


def test_generate_embeddings_sends_correct_request(monkeypatch):

    fake_response = Mock()
    fake_response.json.return_value = {
        "embeddings": [[0.1, 0.2, 0.3]]
    }

    captured = {}

    def fake_post(url, json, timeout):
        captured["url"] = url
        captured["json"] = json
        captured["timeout"] = timeout
        return fake_response

    monkeypatch.setattr(
        "app.rag.embeddings.requests.post",
        fake_post
    )

    generate_embeddings(["Annual leave policy"])

    assert captured["url"] == "http://localhost:11434/api/embed"
    assert captured["json"]["model"] == "all-minilm"
    assert captured["json"]["input"] == ["Annual leave policy"]


def test_generate_embeddings_invalid_response(monkeypatch):

    fake_response = Mock()
    fake_response.json.return_value = {
        "embeddings": []
    }

    monkeypatch.setattr(
        "app.rag.embeddings.requests.post",
        lambda *args, **kwargs: fake_response
    )

    with pytest.raises(ValueError):
        generate_embeddings(["Annual leave policy"])
