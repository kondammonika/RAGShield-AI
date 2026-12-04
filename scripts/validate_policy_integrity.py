import json

from app.rag.vector_store import _get_collection
from app.rag.policy_validator import validate_policy_metadata


def main():
	collection = _get_collection()

	result = collection.get(include=["metadatas"])

	metadata_records = result.get("metadatas", [])

	policy_records = []
	seen_records = set()

	for metadata in metadata_records:
		if not metadata or "policy_id" not in metadata:
			continue

		record = {
			"policy_id": metadata.get("policy_id"),
			"policy_version": metadata.get("policy_version"),
			"policy_status": metadata.get("policy_status"),
		}

		# Remove exact duplicates caused by multiple chunks.
		record_key = json.dumps(record, sort_keys=True)

		if record_key not in seen_records:
			seen_records.add(record_key)
			policy_records.append(record)

	print("\nPOLICY METADATA FOUND IN CHROMADB")
	print("=" * 55)

	for record in policy_records:
		print(record)

	print("\nTOTAL UNIQUE POLICY RECORDS:", len(policy_records))

	validation = validate_policy_metadata(policy_records)

	print("\nPOLICY INTEGRITY VALIDATION")
	print("=" * 55)

	if validation["valid"]:
		print("RESULT: PASS")
		print("All policy versions and statuses are consistent.")
	else:
		print("RESULT: FAIL")

		for error in validation["errors"]:
			print("ERROR:", error)


if __name__ == "__main__":
	main()
