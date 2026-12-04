
import hashlib
import json
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.rag.document_processor import extract_text
from app.rag.chunker import chunk_text
from app.rag.embeddings import generate_embeddings, EMBEDDING_MODEL

from app.rag.vector_store import (
    store_chunks,
    _get_collection,
    delete_document
)

from app.rag.policy_metadata import extract_policy_metadata

from app.rag.policy_validator import (
    prepare_policy_version_transition
)

from app.rag.policy_activation import (
    supersede_previous_active_versions
)


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)


# Configuration

ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_FILE_SIZE = 5 * 1024 * 1024

UPLOAD_DIR = Path("storage/uploads")
METADATA_DIR = Path("storage/metadata")
CHUNKS_DIR = Path("storage/chunks")


def validate_uploaded_policy(policy_metadata: dict) -> None:
    """
    Validate a new policy version against existing versions.

    Allows a new active version only when it is higher than
    all existing versions and the existing policy state is valid.
    """

    policy_id = policy_metadata["policy_id"]

    collection = _get_collection()

    existing_records = collection.get(
        where={"policy_id": policy_id},
        include=["metadatas"]
    )

    existing_metadatas = existing_records.get("metadatas") or []

    policy_records = []
    seen_documents = set()

    # Remove duplicate metadata entries belonging to the same document.
    for metadata in existing_metadatas:

        if not metadata:
            continue

        document_id = metadata.get("document_id")

        if document_id:
            document_key = document_id
        else:
            document_key = (
                metadata.get("policy_id"),
                metadata.get("policy_version"),
                metadata.get("policy_status")
            )

        if document_key in seen_documents:
            continue

        seen_documents.add(document_key)

        policy_records.append({
            "policy_id": metadata.get("policy_id"),
            "policy_version": metadata.get("policy_version"),
            "policy_status": metadata.get("policy_status")
        })

    # Validate the proposed transition without modifying existing records.
    transition_result = prepare_policy_version_transition(
        existing_records=policy_records,
        new_record=policy_metadata
    )

    if not transition_result["valid"]:

        error_details = "; ".join(
            transition_result["errors"]
        )

        raise ValueError(
            f"Policy integrity validation failed: {error_details}"
        )


# GET: List all uploaded documents

@router.get("")
def list_documents():

    if not METADATA_DIR.exists():
        return {
            "documents": [],
            "total": 0
        }

    documents = []

    for metadata_file in METADATA_DIR.glob("*.json"):

        metadata = json.loads(
            metadata_file.read_text(encoding="utf-8")
        )

        documents.append(metadata)

    return {
        "documents": documents,
        "total": len(documents)
    }


# POST: Upload and process a document

@router.post("/ingest", status_code=201)
async def ingest_document(file: UploadFile = File(...)):

    file_extension = Path(file.filename or "").suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Only PDF and TXT are allowed."
        )

    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=422,
            detail="Uploaded file is empty."
        )

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit."
        )

    file_hash = hashlib.sha256(file_content).hexdigest()

    file_path = UPLOAD_DIR / file_hash
    metadata_path = METADATA_DIR / f"{file_hash}.json"
    chunks_path = CHUNKS_DIR / f"{file_hash}.json"

    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="Document already exists."
        )

    for directory in (UPLOAD_DIR, METADATA_DIR, CHUNKS_DIR):

        if directory.exists() and not directory.is_dir():
            raise HTTPException(
                status_code=500,
                detail=f"Storage path is not a directory: {directory}"
            )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    file_path.write_bytes(file_content)

    # Track whether ChromaDB storage was attempted.
    # This allows cleanup even if storage partially succeeds.
    chroma_write_attempted = False

    try:

        # Step 1: Extract document text

        extracted_text = extract_text(
            file_path,
            file_extension
        )

        if not extracted_text.strip():
            raise ValueError(
                "Document contains no extractable text."
            )

        # Step 2: Extract policy metadata

        policy_metadata = extract_policy_metadata(
            extracted_text
        )

        # Step 3: Validate policy version transition

        if policy_metadata:
            validate_uploaded_policy(policy_metadata)

        # Step 4: Split document text into chunks

        chunks = chunk_text(extracted_text)

        if not chunks:
            raise ValueError(
                "No text chunks were generated."
            )

        # Step 5: Generate embeddings

        embeddings = generate_embeddings(chunks)

        if len(embeddings) != len(chunks):
            raise ValueError(
                "Embedding count does not match chunk count."
            )

        if not embeddings:
            raise ValueError(
                "No embeddings were generated for the document."
            )

        # Step 6: Save chunk data

        chunk_data = {
            "document_id": file_hash,
            "filename": file.filename,
            "total_chunks": len(chunks),
            "embedding_model": EMBEDDING_MODEL,
            "embedding_dimensions": len(embeddings[0]),
            "chunks": [
                {
                    "chunk_id": f"{file_hash}_{index + 1}",
                    "chunk_index": index + 1,
                    "text": chunk,
                    "embedding": embedding
                }
                for index, (chunk, embedding)
                in enumerate(zip(chunks, embeddings))
            ]
        }

        chunks_path.write_text(
            json.dumps(chunk_data, indent=4),
            encoding="utf-8"
        )

        # Step 7: Save document metadata

        document_metadata = {
            "document_id": file_hash,
            "filename": file.filename,
            "file_type": file_extension,
            "size_bytes": len(file_content),
            "status": "processed",
            "extracted_text_length": len(extracted_text),
            "chunk_count": len(chunks),
            "embedding_model": EMBEDDING_MODEL,
            "embedding_dimensions": len(embeddings[0]),
            **(policy_metadata or {})
        }

        metadata_path.write_text(
            json.dumps(document_metadata, indent=4),
            encoding="utf-8"
        )

        # Step 8: Store chunks, embeddings and policy metadata

        chroma_write_attempted = True

        stored_count = store_chunks(
            document_id=file_hash,
            filename=file.filename or "unknown",
            chunks=chunks,
            embeddings=embeddings,
            policy_metadata=policy_metadata
        )

        if stored_count != len(chunks):
            raise ValueError(
                "Not all document chunks were stored in ChromaDB."
            )

        # Step 9: Activate the new policy version.
        # This happens only after the new document is indexed
        # and its JSON metadata file has been saved.

        superseded_document_ids = []

        if policy_metadata:

            superseded_document_ids = (
                supersede_previous_active_versions(
                    policy_id=policy_metadata["policy_id"],
                    new_document_id=file_hash
                )
            )

    except Exception as error:

        cleanup_errors = []

        # Remove any ChromaDB chunks created for the new document.
        if chroma_write_attempted:
            try:
                delete_document(file_hash)
            except Exception as cleanup_error:
                cleanup_errors.append(
                    f"ChromaDB cleanup failed: {cleanup_error}"
                )

        # Remove local files belonging to the failed upload.
        for path in (file_path, chunks_path, metadata_path):
            try:
                path.unlink(missing_ok=True)
            except Exception as cleanup_error:
                cleanup_errors.append(
                    f"File cleanup failed for {path}: {cleanup_error}"
                )

        error_detail = str(error)

        if cleanup_errors:
            error_detail += (
                " | Cleanup problems: "
                + "; ".join(cleanup_errors)
            )

        raise HTTPException(
            status_code=422,
            detail=f"Document processing failed: {error_detail}"
        )

    return {
        "message": "Document uploaded, processed and indexed successfully",
        "vector_chunks_stored": stored_count,
        "superseded_document_ids": superseded_document_ids,
        **document_metadata
    }
