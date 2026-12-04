from app.rag.embeddings import generate_embeddings

texts = [
	"Employees receive 20 days of annual leave.",
	"Employees can claim travel reimbursement.",
]

vectors = generate_embeddings(texts)

print("Number of vectors:", len(vectors))
print("Vector dimensions:", len(vectors[0]))
print("First five values:", vectors[0][:5])
