from unittest.mock import Mock, patch

import pytest

from app.llm.ollama_client import generate_response


@patch("app.llm.ollama_client.requests.post")
def test_generate_response_success(mock_post):
	mock_response = Mock()
	mock_response.json.return_value = {
		"response": "Employees receive 20 days of annual leave."
	}
	mock_post.return_value = mock_response

	result = generate_response("How many annual leave days?")

	assert result == "Employees receive 20 days of annual leave."
	mock_response.raise_for_status.assert_called_once()


def test_generate_response_empty_prompt():
	with pytest.raises(ValueError):
		generate_response("")


@patch("app.llm.ollama_client.requests.post")
def test_generate_response_invalid_response(mock_post):
	mock_response = Mock()
	mock_response.json.return_value = {"response": ""}
	mock_post.return_value = mock_response

	with pytest.raises(ValueError):
		generate_response("Tell me about annual leave.")


@patch("app.llm.ollama_client.requests.post")
def test_generate_response_correct_model_and_payload(mock_post):
	mock_response = Mock()
	mock_response.json.return_value = {"response": "Test answer"}
	mock_post.return_value = mock_response

	generate_response("Test question")

	call_args = mock_post.call_args
	assert call_args.kwargs["json"]["model"] == "llama3.2:3b"
	assert call_args.kwargs["json"]["prompt"] == "Test question"
	assert call_args.kwargs["json"]["stream"] is False
