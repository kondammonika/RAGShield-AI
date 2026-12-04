
import uuid


def test_upload_valid_txt(base_url, api_client):

    # Generate fresh content for every test run
    file_content = (
        b"Annual leave entitlement is 20 days. "
        + uuid.uuid4().hex.encode()
    )

    response = api_client.post(
        f"{base_url}/api/v1/documents/ingest",
        files={
            "file": (
                "hr_policy.txt",
                file_content,
                "text/plain"
            )
        }
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["filename"] == "hr_policy.txt"
    assert response_data["file_type"] == ".txt"
    assert response_data["status"] == "processed"
    assert response_data["extracted_text_length"] > 0
    assert response_data["document_id"]
    assert response_data["chunk_count"] > 0


def test_upload_unsupported_file(base_url, api_client):

    response = api_client.post(
        f"{base_url}/api/v1/documents/ingest",
        files={
            "file": (
                "employee.xlsx",
                b"Sample Excel content",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        }
    )

    assert response.status_code == 415


def test_upload_empty_file(base_url, api_client):

    response = api_client.post(
        f"{base_url}/api/v1/documents/ingest",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 422


def test_upload_file_exceeding_size_limit(base_url, api_client):

    large_file_content = b"A" * (5 * 1024 * 1024 + 1)

    response = api_client.post(
        f"{base_url}/api/v1/documents/ingest",
        files={
            "file": (
                "large_policy.txt",
                large_file_content,
                "text/plain"
            )
        }
    )

    assert response.status_code == 413


def test_upload_duplicate_document(base_url, api_client):

    # Generate fresh content for this test run
    file_content = (
        b"RAGShield duplicate test "
        + uuid.uuid4().hex.encode()
    )

    # First upload
    first_response = api_client.post(
        f"{base_url}/api/v1/documents/ingest",
        files={
            "file": (
                "policy.txt",
                file_content,
                "text/plain"
            )
        }
    )

    assert first_response.status_code == 201

    # Second upload with exactly the same content
    second_response = api_client.post(
        f"{base_url}/api/v1/documents/ingest",
        files={
            "file": (
                "policy_copy.txt",
                file_content,
                "text/plain"
            )
        }
    )

    assert second_response.status_code == 409

    assert second_response.json()["detail"] == "Document already exists."


def test_list_documents(base_url, api_client):

    # First upload a document
    file_content = (
        b"Document listing test "
        + uuid.uuid4().hex.encode()
    )

    upload_response = api_client.post(
        f"{base_url}/api/v1/documents/ingest",
        files={
            "file": (
                "listing_test.txt",
                file_content,
                "text/plain"
            )
        }
    )

    assert upload_response.status_code == 201

    uploaded_document = upload_response.json()

    # Now retrieve the document list
    list_response = api_client.get(
        f"{base_url}/api/v1/documents"
    )

    assert list_response.status_code == 200

    response_data = list_response.json()

    assert "documents" in response_data
    assert "total" in response_data
    assert response_data["total"] >= 1

    # Verify that our uploaded document appears in the list
    document_ids = [
        document["document_id"]
        for document in response_data["documents"]
    ]

    assert uploaded_document["document_id"] in document_ids
