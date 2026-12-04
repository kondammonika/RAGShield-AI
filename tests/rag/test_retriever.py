import pytest

from app.rag.retriever import retrieve_chunks


def test_retrieve_chunks(monkeypatch):
	fake_embedding = [[0.1, 0.2, 0.3]]

	fake_results = [
		{
			"chunk_id": "doc123_1",
			"text": "Employees receive 20 days of annual leave.",
			"metadata": {
				"document_id": "doc123",
				"filename": "leave_policy.txt",
				"chunk_index": 1,
			},
			"distance": 0.15,
		}
	]

	monkeypatch.setattr(
		"app.rag.retriever.generate_embeddings",
		lambda texts: fake_embedding,
	)

	captured = {}

	def fake_search(query_embedding, top_k):
		captured["query_embedding"] = query_embedding
		captured["top_k"] = top_k
		return fake_results

	monkeypatch.setattr("app.rag.retriever.search_chunks", fake_search)

	results = retrieve_chunks(
		question="How many annual leave days do employees get?",
		top_k=3,
	)

	assert results == fake_results
	assert captured["query_embedding"] == fake_embedding[0]
	assert captured["top_k"] == 3


def test_retrieve_chunks_with_empty_question():
	with pytest.raises(ValueError):
		retrieve_chunks("")


def test_retrieve_chunks_with_whitespace_question():
	with pytest.raises(ValueError):
		retrieve_chunks("   ")


def test_retrieve_chunks_with_invalid_top_k():
	with pytest.raises(ValueError):
		retrieve_chunks(question="Annual leave days?", top_k=0)
