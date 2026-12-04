from unittest.mock import patch

import pytest

from app.rag.qa import answer_question


@patch("app.rag.qa.generate_response")
@patch("app.rag.qa.retrieve_chunks")
def test_answer_question_success(mock_retrieve, mock_generate):
	mock_retrieve.return_value = [
		{
			"text": "Employees receive 20 days of annual leave.",
			"metadata": {"filename": "leave_policy.txt"},
			"distance": 0.1,
		}
	]
	mock_generate.return_value = "Employees receive 20 days of annual leave."

	result = answer_question(
		"How many annual leave days do employees receive?"
	)

	assert result["answer"] == "Employees receive 20 days of annual leave."
	assert result["sources"] == ["leave_policy.txt"]
	mock_retrieve.assert_called_once()
	mock_generate.assert_called_once()


@patch("app.rag.qa.retrieve_chunks")
def test_answer_question_no_retrieved_chunks(mock_retrieve):
	mock_retrieve.return_value = []

	result = answer_question("What are relocation benefits?")

	assert result["sources"] == []
	assert "could not find relevant information" in result["answer"]


def test_answer_question_empty_question():
	with pytest.raises(ValueError):
		answer_question("")


@patch("app.rag.qa.generate_response")
@patch("app.rag.qa.retrieve_chunks")
def test_answer_question_multiple_chunks_same_source(mock_retrieve, mock_generate):
	mock_retrieve.return_value = [
		{
			"text": "Annual leave is 20 days.",
			"metadata": {"filename": "leave_policy.txt"},
		},
		{
			"text": "Sick leave is 10 days.",
			"metadata": {"filename": "leave_policy.txt"},
		},
	]
	mock_generate.return_value = "Annual leave is 20 days."

	result = answer_question("Tell me about leave.")

	assert result["sources"] == ["leave_policy.txt"]
