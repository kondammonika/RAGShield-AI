from unittest.mock import MagicMock

import pytest

from app.rag import vector_store


def test_update_all_document_chunks(monkeypatch):
	collection = MagicMock()
	collection.get.return_value = {
		"ids": ["doc001_1", "doc001_2"],
		"metadatas": [
			{
				"document_id": "doc001",
				"policy_id": "HR-001",
				"policy_version": 2,
				"policy_status": "active",
			},
			{
				"document_id": "doc001",
				"policy_id": "HR-001",
				"policy_version": 2,
				"policy_status": "active",
			},
		],
	}
	monkeypatch.setattr(vector_store, "_get_collection", lambda: collection)

	updated_count = vector_store.update_document_policy_status(
		"doc001", "superseded"
	)

	assert updated_count == 2
	collection.update.assert_called_once()
	update_arguments = collection.update.call_args.kwargs
	assert update_arguments["ids"] == ["doc001_1", "doc001_2"]
	assert all(
		metadata["policy_status"] == "superseded"
		for metadata in update_arguments["metadatas"]
	)


def test_update_nonexistent_document(monkeypatch):
	collection = MagicMock()
	collection.get.return_value = {"ids": [], "metadatas": []}
	monkeypatch.setattr(vector_store, "_get_collection", lambda: collection)

	result = vector_store.update_document_policy_status(
		"missing-document", "superseded"
	)

	assert result == 0
	collection.update.assert_not_called()


def test_reject_invalid_policy_status():
	with pytest.raises(ValueError, match="Invalid policy status"):
		vector_store.update_document_policy_status("doc001", "pending")


def test_reject_empty_document_id():
	with pytest.raises(ValueError, match="Document ID"):
		vector_store.update_document_policy_status("", "superseded")


def test_preserve_other_metadata_fields(monkeypatch):
	collection = MagicMock()
	original_metadata = {
		"document_id": "doc001",
		"filename": "hr_policy_v2.txt",
		"chunk_index": 1,
		"policy_id": "HR-001",
		"policy_version": 2,
		"policy_status": "active",
	}
	collection.get.return_value = {
		"ids": ["doc001_1"],
		"metadatas": [original_metadata],
	}
	monkeypatch.setattr(vector_store, "_get_collection", lambda: collection)

	vector_store.update_document_policy_status("doc001", "superseded")

	updated_metadata = collection.update.call_args.kwargs["metadatas"][0]
	assert updated_metadata["filename"] == "hr_policy_v2.txt"
	assert updated_metadata["policy_id"] == "HR-001"
	assert updated_metadata["policy_version"] == 2
	assert updated_metadata["chunk_index"] == 1
	assert updated_metadata["policy_status"] == "superseded"
