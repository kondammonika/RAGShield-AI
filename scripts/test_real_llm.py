
from app.llm.ollama_client import generate_response

prompt = """
You are an HR assistant.

Answer this question in one sentence:

How many annual leave days do employees receive?
"""

answer = generate_response(prompt)

print("\nGenerated Answer:")
print(answer)
