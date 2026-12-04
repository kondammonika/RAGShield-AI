
import json
from pathlib import Path

from app.rag.vector_store import (
    _get_collection,
    update_document_policy_status
)

METADATA_DIR = Path("storage/metadata")


def supersede_previous_active_versions(
    policy_id: str,
    new_document_id: str
) -> list[str]:

    if not policy_id or not policy_id.strip():
        raise ValueError("Policy ID cannot be empty.")

    if not new_document_id or not new_document_id.strip():
        raise ValueError("New document ID cannot be empty.")

    collection = _get_collection()

    records = collection.get(
        where={"policy_id": policy_id},
        include=["metadatas"]
    )

    metadatas = records.get("metadatas", [])

    active_documents = {}
    new_document_found = False

    for metadata in metadatas:
        if not metadata:
            continue

        document_id = metadata.get("document_id")

        if (
            document_id == new_document_id
            and metadata.get("policy_status") == "active"
            and metadata.get("policy_id") == policy_id
        ):
            new_document_found = True

        if (
            metadata.get("policy_status") == "active"
            and document_id
            and document_id != new_document_id
        ):
            active_documents[document_id] = True

    if not new_document_found:
        raise ValueError(
            "New active policy document was not found in ChromaDB."
        )

    previous_document_ids = list(active_documents)

    if not previous_document_ids:
        return []

    # The new document's JSON metadata must also exist.
    new_metadata_path = METADATA_DIR / f"{new_document_id}.json"

    if not new_metadata_path.exists():
        raise FileNotFoundError(
            f"New document metadata file not found: {new_metadata_path}"
        )

    original_new_content = new_metadata_path.read_text(
        encoding="utf-8"
    )

    new_metadata = json.loads(original_new_content)

    if (
        new_metadata.get("policy_id") != policy_id
        or new_metadata.get("policy_status") != "active"
    ):
        raise ValueError(
            "New document JSON metadata does not match its active "
            "ChromaDB record."
        )

    original_json = {}
    updated_json = {}

    # Snapshot the previous versions before changing anything.
    for document_id in previous_document_ids:
        metadata_path = METADATA_DIR / f"{document_id}.json"

        if not metadata_path.exists():
            raise FileNotFoundError(
                f"Metadata file not found: {metadata_path}"
            )

        original_content = metadata_path.read_text(
            encoding="utf-8"
        )

        document_metadata = json.loads(original_content)

        original_json[document_id] = original_content

        document_metadata["policy_status"] = "superseded"

        updated_json[document_id] = (
            metadata_path,
            json.dumps(document_metadata, indent=4)
        )

    updated_document_ids = []

    try:
        # Step 1: Supersede previous versions in ChromaDB.
        for document_id in previous_document_ids:
            updated_count = update_document_policy_status(
                document_id,
                "superseded"
            )

            if updated_count == 0:
                raise RuntimeError(
                    f"No ChromaDB chunks updated for {document_id}"
                )

            updated_document_ids.append(document_id)

        # Step 2: Update previous versions' JSON metadata.
        for document_id in previous_document_ids:
            metadata_path, updated_content = updated_json[document_id]

            metadata_path.write_text(
                updated_content,
                encoding="utf-8"
            )

    except Exception as error:

        rollback_errors = []

        # Restore previous versions in ChromaDB.
        for document_id in reversed(updated_document_ids):
            try:
                update_count = update_document_policy_status(
                    document_id,
                    "active"
                )

                if update_count == 0:
                    raise RuntimeError(
                        "No chunks updated during rollback."
                    )

            except Exception as rollback_error:
                rollback_errors.append(
                    f"Previous version rollback failed for "
                    f"{document_id}: {rollback_error}"
                )

        # Mark the newly uploaded version as superseded in ChromaDB.
        try:
            update_count = update_document_policy_status(
                new_document_id,
                "superseded"
            )

            if update_count == 0:
                raise RuntimeError(
                    "No chunks updated for the new document."
                )

        except Exception as rollback_error:
            rollback_errors.append(
                f"New version rollback failed: {rollback_error}"
            )

        # Restore original JSON metadata for previous versions.
        for document_id, original_content in original_json.items():
            try:
                metadata_path = METADATA_DIR / f"{document_id}.json"

                metadata_path.write_text(
                    original_content,
                    encoding="utf-8"
                )

            except Exception as rollback_error:
                rollback_errors.append(
                    f"JSON rollback failed for {document_id}: "
                    f"{rollback_error}"
                )

        # Mark the new version as superseded in its JSON metadata.
        try:
            new_metadata["policy_status"] = "superseded"

            new_metadata_path.write_text(
                json.dumps(new_metadata, indent=4),
                encoding="utf-8"
            )

        except Exception as rollback_error:
            rollback_errors.append(
                f"New JSON metadata rollback failed: {rollback_error}"
            )

        if rollback_errors:
            raise RuntimeError(
                "Policy activation failed and rollback was incomplete: "
                + "; ".join(rollback_errors)
            ) from error

        raise RuntimeError(
            f"Policy activation failed. Previous state restored: {error}"
        ) from error

    return previous_document_ids
