from pathlib import Path
import chromadb

DB_PATH = Path("storage/chroma")
COLLECTION_NAME = "ragshield_documents"

client = chromadb.PersistentClient(path=str(DB_PATH))
collection = client.get_collection(name=COLLECTION_NAME)

records = collection.get(
	include=["documents", "metadatas"]
)

print("\nTOTAL CHUNKS:", len(records["ids"]))
print("=" * 80)

for index, chunk_id in enumerate(records["ids"]):
	metadata = records["metadatas"][index] or {}
	document = records["documents"][index] or ""

	filename = metadata.get("filename", "N/A")
	policy_id = metadata.get("policy_id", "N/A")
	version = metadata.get("policy_version", "N/A")
	status = metadata.get("policy_status", "N/A")

	if "hr" in filename.lower() or policy_id == "HR-001":
		print("\nChunk ID:", chunk_id)
		print("Filename:", filename)
		print("Policy ID:", policy_id)
		print("Version:", version)
		print("Status:", status)
		print("Content:", document[:500])
		print("-" * 80)
