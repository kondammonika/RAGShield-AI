from app.rag.qa import answer_question


questions = [
	"How many annual leave days do employees receive?",
	"What is the travel reimbursement limit?",
]

for question in questions:
	print("\n" + "=" * 60)
	print("QUESTION:", question)

	result = answer_question(question=question, top_k=3)

	print("\nGENERATED ANSWER:")
	print(result["answer"])

	print("\nSOURCE DOCUMENTS:")
	for source in result["sources"]:
		print("-", source)

	print("=" * 60)
