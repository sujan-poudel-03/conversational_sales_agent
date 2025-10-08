from pymongo import MongoClient
from pinecone import Pinecone
from google import genai
from app.settings import settings

# Mongo
mongo_client = MongoClient(settings.MONGODB_URI)
mongo_db = mongo_client[settings.MONGODB_DB_NAME]

# Pinecone
pc = Pinecone(api_key=settings.PINECONE_API_KEY)
pinecone_index = pc.Index(settings.PINECONE_INDEX)

# Gemini client (Developer API)
gemini_client = genai.Client()  # reads GEMINI_API_KEY
