import uuid

from app.rag.embeddings import generate_embeddings
from app.rag.vector_store import search_chunks, store_chunks


# Sample document chunks
chunks = [
	"Employees receive 20 days of annual leave every year.",
	"Employees can claim travel reimbursement up to 25000 rupees.",
	"Employees receive 10 days of sick leave.",
]

# Generate real embeddings using Ollama
embeddings = generate_embeddings(chunks)

print("Generated embeddings:", len(embeddings))
print("Embedding dimensions:", len(embeddings[0]))

# Generate a unique ID for this verification
document_id = f"verification-{uuid.uuid4().hex[:8]}"

# Store chunks and embeddings in ChromaDB
stored_count = store_chunks(
	document_id=document_id,
	filename="verification_policy.txt",
	chunks=chunks,
	embeddings=embeddings,
)

print("\nChunks stored:", stored_count)

# Search using a real question
question = "How many annual leave days do employees receive?"
query_embedding = generate_embeddings([question])[0]

results = search_chunks(query_embedding=query_embedding, top_k=2)

print("\nSearch results:")
for result in results:
	print("\nChunk:", result["text"])
	print("Distance:", result["distance"])
	print("Metadata:", result["metadata"])
