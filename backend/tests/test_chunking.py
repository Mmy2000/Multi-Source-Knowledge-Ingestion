from app.services.chunking import chunk_text


def test_chunk_text_preserves_order_and_overlap() -> None:
    text = " ".join(f"word-{index}" for index in range(120))
    chunks = chunk_text(text, chunk_size=120, overlap=20)

    assert len(chunks) > 1
    assert chunks[0].index == 0
    assert chunks[1].start < chunks[0].end
    assert "word-0" in chunks[0].text


def test_chunk_text_ignores_empty_lines() -> None:
    chunks = chunk_text("\n\nfirst\n\nsecond\n", chunk_size=50, overlap=5)

    assert len(chunks) == 1
    assert chunks[0].text == "first\nsecond"
