from app.rag.retriever import retrieve_chunks


# Ask a question about an uploaded HR document
question = "How many annual leave days do employees receive?"

print("User question:", question)

# Retrieve relevant chunks from ChromaDB
results = retrieve_chunks(
	question=question,
	top_k=3
)

print("\nRetrieved chunks:", len(results))

for index, result in enumerate(results, start=1):
	print(f"\n--- Result {index} ---")
	print("Chunk ID:", result["chunk_id"])
	print("Document:", result["metadata"]["filename"])
	print("Content:", result["text"])
	print("Cosine distance:", result["distance"])
