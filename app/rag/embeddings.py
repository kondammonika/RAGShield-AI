
import os
import requests


# Ollama configuration
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

EMBEDDING_MODEL = "all-minilm"


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Convert text or document chunks into numerical vectors
    using Ollama's embedding API.
    """

    # 1. Validate input
    if not texts:
        return []

    if any(not text.strip() for text in texts):
        raise ValueError("Input text cannot be empty.")

    # 2. Prepare API endpoint
    url = f"{OLLAMA_BASE_URL}/api/embed"

    # 3. Prepare request payload
    payload = {
        "model": EMBEDDING_MODEL,
        "input": texts
    }

    # 4. Send request to Ollama
    response = requests.post(
        url,
        json=payload,
        timeout=120
    )

    # 5. Raise an error if the API request fails
    response.raise_for_status()

    # 6. Extract generated embeddings
    response_data = response.json()

    embeddings = response_data.get("embeddings")

    if embeddings is None or len(embeddings) != len(texts):
        raise ValueError(
            "Ollama returned an unexpected number of embeddings."
        )

    return embeddings
