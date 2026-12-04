
import pytest
from unittest.mock import Mock

from app.rag.vector_store import store_chunks, search_chunks


def test_store_chunks(monkeypatch):

    fake_collection = Mock()

    monkeypatch.setattr(
        "app.rag.vector_store._get_collection",
        lambda: fake_collection
    )

    chunks = [
        "Annual leave is 20 days.",
        "Travel reimbursement is 25000."
    ]

    embeddings = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]

    count = store_chunks(
        document_id="doc123",
        filename="hr_policy.txt",
        chunks=chunks,
        embeddings=embeddings
    )

    assert count == 2

    fake_collection.upsert.assert_called_once()

    call_arguments = fake_collection.upsert.call_args.kwargs

    assert call_arguments["ids"] == [
        "doc123_1",
        "doc123_2"
    ]

    assert call_arguments["documents"] == chunks
    assert call_arguments["embeddings"] == embeddings


def test_store_chunks_with_empty_list():

    count = store_chunks(
        document_id="doc123",
        filename="hr_policy.txt",
        chunks=[],
        embeddings=[]
    )

    assert count == 0


def test_store_chunks_with_mismatched_embeddings():

    with pytest.raises(ValueError):

        store_chunks(
            document_id="doc123",
            filename="hr_policy.txt",
            chunks=["Annual leave is 20 days."],
            embeddings=[]
        )


def test_search_chunks(monkeypatch):

    fake_collection = Mock()

    fake_collection.query.return_value = {
        "ids": [["doc123_1"]],
        "documents": [["Annual leave is 20 days."]],
        "metadatas": [[
            {
                "document_id": "doc123",
                "filename": "hr_policy.txt",
                "chunk_index": 1
            }
        ]],
        "distances": [[0.15]]
    }

    monkeypatch.setattr(
        "app.rag.vector_store._get_collection",
        lambda: fake_collection
    )

    results = search_chunks(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=3
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == "doc123_1"
    assert results[0]["text"] == "Annual leave is 20 days."
    assert results[0]["distance"] == 0.15

    fake_collection.query.assert_called_once()


def test_search_chunks_with_empty_embedding():

    with pytest.raises(ValueError):

        search_chunks(
            query_embedding=[],
            top_k=3
        )


def test_search_chunks_with_invalid_top_k():

    with pytest.raises(ValueError):

        search_chunks(
            query_embedding=[0.1, 0.2, 0.3],
            top_k=0
        )


from unittest.mock import MagicMock, patch

from app.rag.vector_store import delete_document


@patch("app.rag.vector_store._get_collection")
def test_delete_document_success(mock_get_collection):

    mock_collection = MagicMock()
    mock_get_collection.return_value = mock_collection

    mock_collection.get.return_value = {
        "ids": ["doc_1", "doc_2", "doc_3"]
    }

    result = delete_document("document123")

    assert result == 3

    mock_collection.delete.assert_called_once_with(
        where={"document_id": "document123"}
    )


@patch("app.rag.vector_store._get_collection")
def test_delete_document_not_found(mock_get_collection):

    mock_collection = MagicMock()
    mock_get_collection.return_value = mock_collection

    mock_collection.get.return_value = {
        "ids": []
    }

    result = delete_document("unknown_document")

    assert result == 0
    mock_collection.delete.assert_not_called()


def test_delete_document_empty_id():

    import pytest

    with pytest.raises(ValueError):
        delete_document("")
