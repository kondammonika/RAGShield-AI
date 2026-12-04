from unittest.mock import MagicMock

from app.rag.vector_store import search_chunks


def create_mock_collection():
	collection = MagicMock()

	collection.count.return_value = 5

	collection.query.return_value = {
		"ids": [[
			"hr_v1_1",
			"hr_v2_1",
			"travel_v1_1",
			"travel_v2_1",
			"general_1"
		]],
		"documents": [[
			"Annual leave is 15 days.",
			"Annual leave is 20 days.",
			"Travel limit is INR 20000.",
			"Travel limit is INR 25000.",
			"General company information."
		]],
		"metadatas": [[
			{
				"filename": "hr_policy_v1.txt",
				"policy_id": "HR-001",
				"policy_version": 1,
				"policy_status": "superseded"
			},
			{
				"filename": "hr_policy_v2.txt",
				"policy_id": "HR-001",
				"policy_version": 2,
				"policy_status": "active"
			},
			{
				"filename": "travel_policy_v1.txt",
				"policy_id": "TR-001",
				"policy_version": 1,
				"policy_status": "superseded"
			},
			{
				"filename": "travel_policy_v2.txt",
				"policy_id": "TR-001",
				"policy_version": 2,
				"policy_status": "active"
			},
			{
				"filename": "general_document.txt",
				"document_id": "general-001"
			}
		]],
		"distances": [[
			0.10,
			0.20,
			0.30,
			0.40,
			0.50
		]]
	}

	return collection


def test_superseded_policies_are_excluded(monkeypatch):
	collection = create_mock_collection()

	monkeypatch.setattr(
		"app.rag.vector_store._get_collection",
		lambda: collection
	)

	results = search_chunks(
		query_embedding=[0.1, 0.2, 0.3],
		top_k=5
	)

	filenames = [
		result["metadata"]["filename"]
		for result in results
	]

	assert "hr_policy_v1.txt" not in filenames
	assert "travel_policy_v1.txt" not in filenames


def test_active_policies_are_included(monkeypatch):
	collection = create_mock_collection()

	monkeypatch.setattr(
		"app.rag.vector_store._get_collection",
		lambda: collection
	)

	results = search_chunks(
		query_embedding=[0.1, 0.2, 0.3],
		top_k=5
	)

	filenames = [
		result["metadata"]["filename"]
		for result in results
	]

	assert "hr_policy_v2.txt" in filenames
	assert "travel_policy_v2.txt" in filenames


def test_documents_without_policy_metadata_are_included(monkeypatch):
	collection = create_mock_collection()

	monkeypatch.setattr(
		"app.rag.vector_store._get_collection",
		lambda: collection
	)

	results = search_chunks(
		query_embedding=[0.1, 0.2, 0.3],
		top_k=5
	)

	filenames = [
		result["metadata"]["filename"]
		for result in results
	]

	assert "general_document.txt" in filenames


def test_top_k_applied_after_policy_filtering(monkeypatch):
	collection = create_mock_collection()

	monkeypatch.setattr(
		"app.rag.vector_store._get_collection",
		lambda: collection
	)

	results = search_chunks(
		query_embedding=[0.1, 0.2, 0.3],
		top_k=2
	)

	assert len(results) == 2

	for result in results:
		assert result["metadata"].get("policy_status") != "superseded"


def test_empty_collection_returns_empty_results(monkeypatch):
	collection = MagicMock()
	collection.count.return_value = 0

	monkeypatch.setattr(
		"app.rag.vector_store._get_collection",
		lambda: collection
	)

	results = search_chunks(
		query_embedding=[0.1, 0.2, 0.3],
		top_k=3
	)

	assert results == []
	collection.query.assert_not_called()


def test_all_superseded_policies_return_no_results(monkeypatch):
	collection = MagicMock()

	collection.count.return_value = 2

	collection.query.return_value = {
		"ids": [["old_1", "old_2"]],
		"documents": [["Old policy 1", "Old policy 2"]],
		"metadatas": [[
			{"policy_status": "superseded"},
			{"policy_status": "superseded"}
		]],
		"distances": [[0.1, 0.2]]
	}

	monkeypatch.setattr(
		"app.rag.vector_store._get_collection",
		lambda: collection
	)

	results = search_chunks(
		query_embedding=[0.1, 0.2, 0.3],
		top_k=3
	)

	assert results == []
