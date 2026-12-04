from fastapi.testclient import TestClient

from app.main import app
from app.api import documents


def test_real_api_rejects_duplicate_policy_version(tmp_path, monkeypatch):
	# Use temporary folders so the test does not modify actual files.
	monkeypatch.setattr(documents, "UPLOAD_DIR", tmp_path / "uploads")
	monkeypatch.setattr(documents, "METADATA_DIR", tmp_path / "metadata")
	monkeypatch.setattr(documents, "CHUNKS_DIR", tmp_path / "chunks")

	# Connect to the actual ChromaDB collection.
	collection = documents._get_collection()
	count_before = collection.count()

	invalid_policy = """
NEXORA TECHNOLOGIES
HUMAN RESOURCES POLICY
Policy ID: HR-001
Version: 2
Status: Active

Annual Leave:
Employees receive 25 days of annual leave per year.
"""

	client = TestClient(app)
	response = client.post(
		"/api/v1/documents/ingest",
		files={
			"file": (
				"duplicate_hr_policy.txt",
				invalid_policy.encode("utf-8"),
				"text/plain",
			)
		},
	)

	assert response.status_code == 422
	assert "Duplicate version" in response.json()["detail"]
	assert collection.count() == count_before

	# Rejected document files should be cleaned up.
	assert list((tmp_path / "uploads").iterdir()) == []
	assert list((tmp_path / "metadata").iterdir()) == []
	assert list((tmp_path / "chunks").iterdir()) == []
