
from unittest.mock import MagicMock

import pytest

from app.api.documents import validate_uploaded_policy


def create_existing_policy_records(records):
    """Create a mock ChromaDB collection."""

    collection = MagicMock()
    collection.get.return_value = {
        "metadatas": records
    }

    return collection


def test_reject_duplicate_policy_version(monkeypatch):

    existing_records = [
        {
            "document_id": "doc-001",
            "policy_id": "HR-001",
            "policy_version": 2,
            "policy_status": "active",
        }
    ]

    collection = create_existing_policy_records(existing_records)

    monkeypatch.setattr(
        "app.api.documents._get_collection",
        lambda: collection
    )

    uploaded_policy = {
        "policy_id": "HR-001",
        "policy_version": 2,
        "policy_status": "active",
    }

    with pytest.raises(ValueError, match="Duplicate version"):
        validate_uploaded_policy(uploaded_policy)


def test_reject_multiple_active_versions(monkeypatch):

    existing_records = [
        {
            "document_id": "doc-001",
            "policy_id": "HR-001",
            "policy_version": 1,
            "policy_status": "active",
        },
        {
            "document_id": "doc-002",
            "policy_id": "HR-001",
            "policy_version": 2,
            "policy_status": "active",
        },
    ]

    collection = create_existing_policy_records(existing_records)

    monkeypatch.setattr(
        "app.api.documents._get_collection",
        lambda: collection
    )

    uploaded_policy = {
        "policy_id": "HR-001",
        "policy_version": 3,
        "policy_status": "active",
    }

    with pytest.raises(ValueError, match="exactly one active"):
        validate_uploaded_policy(uploaded_policy)


def test_accept_valid_new_policy_version(monkeypatch):

    existing_records = [
        {
            "document_id": "doc-001",
            "policy_id": "HR-001",
            "policy_version": 1,
            "policy_status": "superseded",
        }
    ]

    collection = create_existing_policy_records(existing_records)

    monkeypatch.setattr(
        "app.api.documents._get_collection",
        lambda: collection
    )

    uploaded_policy = {
        "policy_id": "HR-001",
        "policy_version": 2,
        "policy_status": "active",
    }

    validate_uploaded_policy(uploaded_policy)


def test_duplicate_chunks_are_deduplicated(monkeypatch):

    existing_records = [
        {
            "document_id": "doc-001",
            "policy_id": "HR-001",
            "policy_version": 1,
            "policy_status": "superseded",
        },
        {
            "document_id": "doc-001",
            "policy_id": "HR-001",
            "policy_version": 1,
            "policy_status": "superseded",
        },
    ]

    collection = create_existing_policy_records(existing_records)

    monkeypatch.setattr(
        "app.api.documents._get_collection",
        lambda: collection
    )

    uploaded_policy = {
        "policy_id": "HR-001",
        "policy_version": 2,
        "policy_status": "active",
    }

    # Multiple chunks from the same document count as one version.
    validate_uploaded_policy(uploaded_policy)
