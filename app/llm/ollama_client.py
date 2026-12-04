import os
import requests

OLLAMA_BASE_URL = os.getenv(
	"OLLAMA_BASE_URL",
	"http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
	"OLLAMA_MODEL",
	"llama3.2:3b"
)


def generate_response(prompt: str) -> str:

	if not prompt or not prompt.strip():
		raise ValueError("Prompt cannot be empty.")

	url = f"{OLLAMA_BASE_URL}/api/generate"

	payload = {
		"model": OLLAMA_MODEL,
		"prompt": prompt,
		"stream": False
	}

	response = requests.post(
		url,
		json=payload,
		timeout=120
	)

	response.raise_for_status()

	response_data = response.json()

	answer = response_data.get("response")

	if not isinstance(answer, str) or not answer.strip():
		raise ValueError("Ollama returned an empty or invalid response.")

	return answer.strip()
