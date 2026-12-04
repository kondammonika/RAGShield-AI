from app.rag.embeddings import generate_embeddings
from app.rag.vector_store import search_chunks


def retrieve_chunks(
	question: str,
	top_k: int = 3
) -> list[dict]:
	"""
	Convert a user question into an embedding
	and retrieve the most relevant document chunks.
	"""

	# 1. Validate question
	if not question or not question.strip():
		raise ValueError("Question cannot be empty.")

	# 2. Validate number of results
	if top_k <= 0:
		raise ValueError("top_k must be greater than zero.")

	# 3. Generate embedding for the question
	query_embedding = generate_embeddings([question])[0]

	# 4. Search ChromaDB using the question embedding
	matching_chunks = search_chunks(
		query_embedding=query_embedding,
		top_k=top_k
	)

	# 5. Return retrieved chunks
	return matching_chunks
