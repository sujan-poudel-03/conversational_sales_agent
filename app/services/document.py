import pathlib


class DocumentService:
    def read_and_chunk(self, path: str, size: int = 4000):
        text = pathlib.Path(path).read_text(encoding="utf-8")
        chunks = [text[i : i + size] for i in range(0, len(text), size)]
        return [c for c in chunks if c.strip()]
