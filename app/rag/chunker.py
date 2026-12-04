
def chunk_text(
    text: str,
    chunk_size: int = 100,
    overlap: int = 20
) -> list[str]:

    # Validate chunk settings
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    if overlap < 0:
        raise ValueError("Overlap cannot be negative")

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    # Convert text into individual words
    words = text.split()

    # Store generated chunks
    chunks = []

    # Starting position
    start = 0

    while start < len(words):

        # Calculate ending position
        end = start + chunk_size

        # Create one chunk
        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        # Stop if all words have been covered
        if end >= len(words):
            break

        # Move forward while retaining overlap
        start = end - overlap

    return chunks
