from app.rag.retriever import retrieve_chunks
from app.rag.qa import answer_question


questions = [
	"How many annual leave days do employees receive?",
	"What is the travel reimbursement limit?"
]


for question in questions:

	print("\n" + "=" * 70)
	print("QUESTION:", question)
	print("=" * 70)

	# Step 1: Verify retrieved documents
	retrieved_chunks = retrieve_chunks(
		question=question,
		top_k=1
	)

	print("\nRETRIEVED DOCUMENTS:")

	for chunk in retrieved_chunks:
		metadata = chunk.get("metadata") or {}

		print(
			f"Document: {metadata.get('filename')}"
		)
		print(
			f"Policy ID: {metadata.get('policy_id', 'N/A')}"
		)
		print(
			f"Version: {metadata.get('policy_version', 'N/A')}"
		)
		print(
			f"Status: {metadata.get('policy_status', 'N/A')}"
		)
		print(
			f"Content: {chunk['text']}"
		)
		print("-" * 50)

	# Step 2: Generate the actual answer
	result = answer_question(
		question=question,
		top_k=1
	)

	print("\nGENERATED ANSWER:")
	print(result["answer"])

	print("\nSOURCE DOCUMENTS:")
	for source in result["sources"]:
		print("-", source)

print("\nPolicy verification completed.")
