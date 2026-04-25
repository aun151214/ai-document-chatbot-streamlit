from src.text_splitter import split_text


def test_split_text_returns_chunks():
    text = "This is a test sentence. " * 100
    chunks = split_text(text, chunk_size=100, overlap=20)
    assert len(chunks) > 1
    assert all(chunk.strip() for chunk in chunks)


def test_split_text_empty_input():
    assert split_text("") == []
