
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
from app.rag.policy_validator import prepare_policy_version_transition
from app.rag.policy_activation import supersede_previous_active_versions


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
    Validate a new policy version against existing versions
    stored in ChromaDB.

    A new active version is allowed when its version number
    is greater than all existing versions. The transition
    itself is performed only after successful indexing.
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

    # Deduplicate metadata belonging to the same document.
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

    # Prepare and validate the proposed version transition.
    transition_result = prepare_policy_version_transition(
        existing_records=policy_records,
        new_record=policy_metadata
    )

    if not transition_result["valid"]:
        error_details = "; ".join(transition_result["errors"])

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

        try:
            metadata = json.loads(
                metadata_file.read_text(encoding="utf-8")
            )
            documents.append(metadata)

        except (json.JSONDecodeError, OSError):
            continue

    return {
        "documents": documents,
        "total": len(documents)
    }


# POST: Upload and process a document
@router.post("/ingest", status_code=201)
async def ingest_document(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=422,
            detail="Filename is required."
        )

    file_extension = Path(file.filename).suffix.lower()

    # Validate file type.
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Only PDF and TXT are allowed."
        )

    # Read uploaded content.
    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=422,
            detail="Uploaded file is empty."
        )

    # Validate file size.
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit."
        )

    # Generate a unique document ID.
    file_hash = hashlib.sha256(file_content).hexdigest()

    file_path = UPLOAD_DIR / file_hash
    metadata_path = METADATA_DIR / f"{file_hash}.json"
    chunks_path = CHUNKS_DIR / f"{file_hash}.json"

    # Reject duplicate documents.
    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="Document already exists."
        )

    # Validate storage paths.
    for directory in (UPLOAD_DIR, METADATA_DIR, CHUNKS_DIR):

        if directory.exists() and not directory.is_dir():
            raise HTTPException(
                status_code=500,
                detail=f"Storage path is not a directory: {directory}"
            )

    # Create storage directories.
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    # Save uploaded file.
    file_path.write_bytes(file_content)

    stored_count = 0
    chroma_write_attempted = False
    document_metadata = {}
    superseded_document_ids = []

    try:
        # Step 1: Extract document text.
        extracted_text = extract_text(
            file_path,
            file_extension
        )

        if not extracted_text.strip():
            raise ValueError(
                "Document contains no extractable text."
            )

        # Step 2: Extract policy metadata.
        policy_metadata = extract_policy_metadata(extracted_text)

        # Step 3: Validate policy version transition.
        if policy_metadata:
            validate_uploaded_policy(policy_metadata)

        # Step 4: Split document text into chunks.
        chunks = chunk_text(extracted_text)

        if not chunks:
            raise ValueError(
                "No text chunks were generated."
            )

        # Step 5: Generate embeddings.
        embeddings = generate_embeddings(chunks)

        if len(embeddings) != len(chunks):
            raise ValueError(
                "Embedding count does not match chunk count."
            )

        if not embeddings:
            raise ValueError(
                "No embeddings were generated for the document."
            )

        # Step 6: Save chunk data.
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

        # Step 7: Save document metadata.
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

        # Step 8: Store chunks, embeddings and policy metadata.
        # Set the flag before calling store_chunks so that
        # partial indexing can also be cleaned up on failure.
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

        # Step 9: Activate the newly indexed policy version.
        # This updates the previous active version only after
        # the new document is stored in ChromaDB and JSON.
        if policy_metadata:
            superseded_document_ids = (
                supersede_previous_active_versions(
                    policy_id=policy_metadata["policy_id"],
                    new_document_id=file_hash
                )
            )

    except Exception as error:

        # Clean up newly indexed ChromaDB records if necessary.
        if chroma_write_attempted:
            try:
                delete_document(file_hash)
            except Exception:
                pass

        # Remove newly created local files.
        file_path.unlink(missing_ok=True)
        chunks_path.unlink(missing_ok=True)
        metadata_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail=f"Document processing failed: {str(error)}"
        )

    return {
        "message": "Document uploaded, processed and indexed successfully",
        "vector_chunks_stored": stored_count,
        "superseded_document_ids": superseded_document_ids,
        **document_metadata
    }
