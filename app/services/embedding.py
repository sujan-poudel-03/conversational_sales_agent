from typing import List
import numpy as np
from google import genai
from app.settings import settings

_client = genai.Client()


class EmbeddingService:
    def __init__(self):
        self.client = _client
        self.model = settings.EMBED_MODEL
        self.dim = settings.EMBED_OUTPUT_DIM

    def _l2(self, v: List[float]) -> List[float]:
        arr = np.asarray(v, dtype=np.float32)
        n = np.linalg.norm(arr) or 1.0
        return (arr / n).tolist()

    def embed(self, texts: List[str]) -> List[List[float]]:
        # NOTE: some versions omit output_dim override; ensure Pinecone index matches actual dim
        resp = self.client.models.embed_content(
            model=self.model,
            contents=texts,
        )
        vectors = [e.values for e in resp.embeddings]
        return [self._l2(v) for v in vectors]
