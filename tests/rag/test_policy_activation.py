
import json
from pathlib import Path

import pytest

from app.rag import policy_activation


def test_supersede_previous_active_version(
    tmp_path, monkeypatch
):
    old_document_id = "old-document"
    new_document_id = "new-document"

    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    old_metadata_path = metadata_dir / f"{old_document_id}.json"

    old_metadata_path.write_text(
        json.dumps({
            "document_id": old_document_id,
            "policy_id": "HR-001",
            "policy_version": 1,
            "policy_status": "active"
        }),
        encoding="utf-8"
    )
    new_metadata_path = metadata_dir / f"{new_document_id}.json"

    new_metadata_path.write_text(
    json.dumps({
        "document_id": new_document_id,
        "policy_id": "HR-001",
        "policy_status": "active"
    }),
    encoding="utf-8"
)
    monkeypatch.setattr(
        policy_activation,
        "METADATA_DIR",
        metadata_dir
    )

    class FakeCollection:
        def get(self, **kwargs):
            return {
                "ids": [
                    "old-chunk-1",
                    "old-chunk-2",
                    "new-chunk-1"
                ],
                "metadatas": [
                    {
                        "document_id": old_document_id,
                        "policy_id": "HR-001",
                        "policy_status": "active"
                    },
                    {
                        "document_id": old_document_id,
                        "policy_id": "HR-001",
                        "policy_status": "active"
                    },
                    {
                        "document_id": new_document_id,
                        "policy_id": "HR-001",
                        "policy_status": "active"
                    }
                ]
            }

    monkeypatch.setattr(
        policy_activation,
        "_get_collection",
        lambda: FakeCollection()
    )

    update_calls = []

    def fake_update(document_id, status):
        update_calls.append((document_id, status))
        return 2

    monkeypatch.setattr(
        policy_activation,
        "update_document_policy_status",
        fake_update
    )

    result = policy_activation.supersede_previous_active_versions(
        "HR-001",
        new_document_id
    )

    assert result == [old_document_id]

    assert update_calls == [
        (old_document_id, "superseded")
    ]

    updated_metadata = json.loads(
        old_metadata_path.read_text(encoding="utf-8")
    )

    assert updated_metadata["policy_status"] == "superseded"


def test_reject_when_new_document_not_found(
    monkeypatch
):
    class FakeCollection:
        def get(self, **kwargs):
            return {
                "ids": ["old-chunk"],
                "metadatas": [
                    {
                        "document_id": "old-document",
                        "policy_id": "HR-001",
                        "policy_status": "active"
                    }
                ]
            }

    monkeypatch.setattr(
        policy_activation,
        "_get_collection",
        lambda: FakeCollection()
    )

    with pytest.raises(
        ValueError,
        match="New active policy document was not found"
    ):
        policy_activation.supersede_previous_active_versions(
            "HR-001",
            "new-document"
        )


def test_rollback_chromadb_when_json_update_fails(
    tmp_path, monkeypatch
):
    old_document_id = "old-document"
    new_document_id = "new-document"

    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    old_metadata_path = metadata_dir / f"{old_document_id}.json"

    original_metadata = {
        "document_id": old_document_id,
        "policy_id": "HR-001",
        "policy_status": "active"
    }

    old_metadata_path.write_text(
        json.dumps(original_metadata),
        encoding="utf-8"
    )

    new_metadata_path = metadata_dir / f"{new_document_id}.json"

    new_metadata_path.write_text(
    json.dumps({
        "document_id": new_document_id,
        "policy_id": "HR-001",
        "policy_status": "active"
    }),
    encoding="utf-8"
)
    monkeypatch.setattr(
        policy_activation,
        "METADATA_DIR",
        metadata_dir
    )

    class FakeCollection:
        def get(self, **kwargs):
            return {
                "ids": ["old-chunk", "new-chunk"],
                "metadatas": [
                    {
                        "document_id": old_document_id,
                        "policy_id": "HR-001",
                        "policy_status": "active"
                    },
                    {
                        "document_id": new_document_id,
                        "policy_id": "HR-001",
                        "policy_status": "active"
                    }
                ]
            }

    monkeypatch.setattr(
        policy_activation,
        "_get_collection",
        lambda: FakeCollection()
    )

    update_calls = []

    def fake_update(document_id, status):
        update_calls.append((document_id, status))
        return 1

    monkeypatch.setattr(
        policy_activation,
        "update_document_policy_status",
        fake_update
    )

    # Fail only the first write.
    # The second write must be allowed to restore the original JSON.
    original_write_text = Path.write_text
    write_attempts = {"count": 0}

    def fail_only_first_write(self, *args, **kwargs):
        write_attempts["count"] += 1

        if write_attempts["count"] == 1:
            raise OSError("Simulated metadata write failure")

        return original_write_text(self, *args, **kwargs)

    monkeypatch.setattr(
        Path,
        "write_text",
        fail_only_first_write
    )

    with pytest.raises(
        RuntimeError,
        match="Previous state restored"
    ):
        policy_activation.supersede_previous_active_versions(
            "HR-001",
            new_document_id
        )

    # Verify ChromaDB rollback.
    assert update_calls == [
    (old_document_id, "superseded"),
    (old_document_id, "active"),
    (new_document_id, "superseded")
]

    # Verify JSON rollback.
    restored_metadata = json.loads(
        old_metadata_path.read_text(encoding="utf-8")
    )

    

    assert restored_metadata["policy_status"] == "active"

    new_metadata = json.loads(
    new_metadata_path.read_text(encoding="utf-8")
)

    assert new_metadata["policy_status"] == "superseded"


def test_no_previous_active_version(
    monkeypatch
):
    new_document_id = "new-document"

    class FakeCollection:
        def get(self, **kwargs):
            return {
                "ids": ["new-chunk"],
                "metadatas": [
                    {
                        "document_id": new_document_id,
                        "policy_id": "HR-001",
                        "policy_status": "active"
                    }
                ]
            }

    monkeypatch.setattr(
        policy_activation,
        "_get_collection",
        lambda: FakeCollection()
    )

    update_calls = []

    def fake_update(document_id, status):
        update_calls.append((document_id, status))
        return 1

    monkeypatch.setattr(
        policy_activation,
        "update_document_policy_status",
        fake_update
    )

    result = policy_activation.supersede_previous_active_versions(
        "HR-001",
        new_document_id
    )

    assert result == []
    assert update_calls == []
