import hashlib
import time
from app.deps import get_pinecone_index


class StorageService:
    def __init__(self, ctx):
        self.ctx = ctx

    def _ns(self):
        return f"org_{self.ctx['org_id']}__branch_{self.ctx['branch_id']}"

    def upsert(self, chunks, vecs, doc_meta: dict):
        pinecone_index = get_pinecone_index()
        h = hashlib.sha1((doc_meta.get("path", "") + str(time.time())).encode()).hexdigest()[:12]
        ids = [f"doc_{h}_chunk_{i}" for i in range(len(chunks))]
        meta_common = {
            "org_id": self.ctx["org_id"],
            "branch_id": self.ctx["branch_id"],
            "path": doc_meta.get("path", ""),
            "created_by": self.ctx["user_id"],
        }
        vectors = [
            {
                "id": ids[i],
                "values": vecs[i],
                "metadata": {**meta_common, "chunk_idx": i, "text": chunks[i]},
            }
            for i in range(len(chunks))
        ]
        pinecone_index.upsert(vectors=vectors, namespace=self._ns())
        return {"doc_id": f"doc_{h}"}
