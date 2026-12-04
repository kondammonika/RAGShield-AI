
from pathlib import Path

import chromadb


# Persistent database location
VECTOR_DB_DIR = Path("storage/chroma")

# ChromaDB collection name
COLLECTION_NAME = "ragshield_documents"


def _get_collection():
    """
    Create or connect to the persistent ChromaDB collection.
    """

    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_DIR)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "hnsw:space": "cosine"
        }
    )

    return collection


def store_chunks(
    document_id: str,
    filename: str,
    chunks: list[str],
    embeddings: list[list[float]],
    policy_metadata: dict | None = None
) -> int:
    """
    Store document chunks, embeddings and policy metadata
    in ChromaDB.
    """

    if not chunks:
        return 0

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    if any(not chunk.strip() for chunk in chunks):
        raise ValueError("Chunks cannot contain empty text.")

    if any(not embedding for embedding in embeddings):
        raise ValueError("Embeddings cannot be empty.")

    chunk_ids = [
        f"{document_id}_{index + 1}"
        for index in range(len(chunks))
    ]

    metadatas = []

    for index in range(len(chunks)):
        metadata = {
            "document_id": document_id,
            "filename": filename,
            "chunk_index": index + 1
        }

        if policy_metadata:
            metadata.update(policy_metadata)

        metadatas.append(metadata)

    collection = _get_collection()

    collection.upsert(
        ids=chunk_ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def update_document_policy_status(
    document_id: str,
    new_status: str
) -> int:
    """
    Update the policy status of every chunk belonging
    to a document.

    Returns the number of updated chunks.
    """

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    if new_status not in {"active", "superseded"}:
        raise ValueError("Invalid policy status.")

    collection = _get_collection()

    existing_records = collection.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    chunk_ids = existing_records.get("ids", [])
    metadatas = existing_records.get("metadatas", [])

    if not chunk_ids:
        return 0

    updated_metadatas = []

    for metadata in metadatas:
        updated_metadata = dict(metadata or {})
        updated_metadata["policy_status"] = new_status
        updated_metadatas.append(updated_metadata)

    collection.update(
        ids=chunk_ids,
        metadatas=updated_metadatas
    )

    return len(chunk_ids)


def search_chunks(
    query_embedding: list[float],
    top_k: int = 3
) -> list[dict]:
    """
    Search ChromaDB, exclude superseded policy chunks,
    and return the top relevant results.
    """

    if not query_embedding:
        raise ValueError("Query embedding cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    collection = _get_collection()

    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=total_chunks
    )

    matching_chunks = []

    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for index in range(len(ids)):

        metadata = metadatas[index] or {}

        policy_status = metadata.get("policy_status")

        if (
            isinstance(policy_status, str)
            and policy_status.strip().lower() == "superseded"
        ):
            continue

        matching_chunks.append({
            "chunk_id": ids[index],
            "text": documents[index],
            "metadata": metadata,
            "distance": distances[index]
        })

    return matching_chunks[:top_k]


def delete_document(document_id: str) -> int:
    """
    Delete all chunks belonging to a document.
    """

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    collection = _get_collection()

    existing_records = collection.get(
        where={"document_id": document_id},
        include=[]
    )

    chunk_ids = existing_records.get("ids", [])

    if not chunk_ids:
        return 0

    collection.delete(
        where={"document_id": document_id}
    )

    return len(chunk_ids)
