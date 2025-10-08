from typing import List
from app.deps import get_pinecone_index
from app.services.embedding import EmbeddingService
from app.services.llm import LLMService


class Retriever:
    def __init__(self, ctx):
        self.ctx = ctx
        self.embed = EmbeddingService()
        self.llm = LLMService()

    def _ns(self):
        return f"org_{self.ctx['org_id']}__branch_{self.ctx['branch_id']}"

    def answer(self, query: str) -> str:
        pinecone_index = get_pinecone_index()
        qv = self.embed.embed([query])[0]
        res = pinecone_index.query(
            vector=qv,
            namespace=self._ns(),
            top_k=4,
            include_metadata=True,
            include_values=False,
        )
        matches = res.get("matches", []) if isinstance(res, dict) else res.matches
        contexts: List[str] = []
        for m in matches:
            md = m["metadata"] if isinstance(m, dict) else m.metadata
            contexts.append(md.get("text", ""))
        return self.llm.compose_answer(query, contexts)
