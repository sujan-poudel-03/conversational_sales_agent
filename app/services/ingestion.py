from app.services.document import DocumentService
from app.services.embedding import EmbeddingService
from app.services.storage import StorageService


class IngestionService:
    def __init__(self, ctx):
        self.ctx = ctx

    def run(self, path: str):
        ds = DocumentService()
        chunks = ds.read_and_chunk(path)  # List[str]
        vecs = EmbeddingService().embed(chunks)  # List[List[float]]
        storage = StorageService(self.ctx)
        result = storage.upsert(chunks, vecs, doc_meta={"path": path})
        return {"doc_id": result["doc_id"], "ingested_chunks": len(chunks)}
