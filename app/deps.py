from typing import Optional
from pymongo import MongoClient
from pinecone import Pinecone
from pinecone.exceptions import NotFoundException
from google import genai
from app.settings import settings

# Mongo
mongo_client = MongoClient(settings.MONGODB_URI)
mongo_db = mongo_client[settings.MONGODB_DB_NAME]

# Pinecone
pc = Pinecone(api_key=settings.PINECONE_API_KEY)
_pinecone_index: Optional[object]
try:
    _pinecone_index = pc.Index(settings.PINECONE_INDEX)
except NotFoundException:
    _pinecone_index = None


def get_pinecone_index():
    if _pinecone_index is None:
        raise RuntimeError(
            f"Pinecone index '{settings.PINECONE_INDEX}' not found. "
            "Create it (dimension=768, metric=cosine) or update PINECONE_INDEX."
        )
    return _pinecone_index


# Gemini client (Developer API)
gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
