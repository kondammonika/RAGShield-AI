from pathlib import Path
import chromadb

client = chromadb.PersistentClient(
	path=str(Path("storage/chroma"))
)

collection = client.get_or_create_collection(
	name="ragshield_documents"
)

records = collection.get(
	include=["metadatas"]
)

documents = {}

for metadata in records["metadatas"]:
	document_id = metadata.get("document_id", "Unknown")
	filename = metadata.get("filename", "Unknown")

	key = (document_id, filename)

	documents[key] = documents.get(key, 0) + 1

print("\nDOCUMENTS STORED IN CHROMADB")
print("=" * 60)

for (document_id, filename), count in documents.items():
	print(f"Document ID : {document_id}")
	print(f"Filename    : {filename}")
	print(f"Chunks      : {count}")
	print("-" * 60)

print("Total document groups:", len(documents))
print("Total chunks:", len(records["ids"]))
