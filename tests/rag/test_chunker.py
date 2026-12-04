import pytest

from app.rag.chunker import chunk_text


def test_chunk_text_with_default_settings():
	text = " ".join(f"word{i}" for i in range(180))

	chunks = chunk_text(text)

	assert len(chunks) == 2
	assert len(chunks[0].split()) == 100
	assert len(chunks[1].split()) == 100


def test_chunk_overlap():
	text = " ".join(f"word{i}" for i in range(180))

	chunks = chunk_text(text)

	first_chunk_words = chunks[0].split()
	second_chunk_words = chunks[1].split()

	assert first_chunk_words[-20:] == second_chunk_words[:20]


def test_chunk_small_text():
	text = "Annual leave entitlement is 20 days"

	chunks = chunk_text(text)

	assert len(chunks) == 1
	assert chunks[0] == text


def test_chunk_empty_text():
	chunks = chunk_text("")

	assert chunks == []


def test_invalid_chunk_size():
	with pytest.raises(ValueError):
		chunk_text("Some sample text", chunk_size=0)


def test_overlap_greater_than_chunk_size():
	with pytest.raises(ValueError):
		chunk_text("Some sample text", chunk_size=10, overlap=10)
