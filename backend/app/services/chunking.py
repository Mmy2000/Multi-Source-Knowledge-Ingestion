from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    text: str
    index: int
    start: int
    end: int


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[TextChunk]:
    normalized = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    if not normalized:
        return []

    chunks: list[TextChunk] = []
    start = 0
    index = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        if end < len(normalized):
            boundary = max(normalized.rfind("\n", start, end), normalized.rfind(". ", start, end))
            if boundary > start + chunk_size * 0.45:
                end = boundary + 1
        chunks.append(TextChunk(normalized[start:end].strip(), index, start, end))
        index += 1
        if end >= len(normalized):
            break
        start = max(0, end - overlap)
    return chunks
