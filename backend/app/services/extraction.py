from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


class UnsupportedFileType(ValueError):
    pass


def extract_text(filename: str, content: bytes) -> tuple[str, str]:
    suffix = Path(filename).suffix.lower()
    if suffix in {".txt", ".md"}:
        return content.decode("utf-8", errors="replace"), "text/markdown" if suffix == ".md" else "text/plain"
    if suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages), "application/pdf"
    raise UnsupportedFileType(f"{filename} is not a supported file type")
