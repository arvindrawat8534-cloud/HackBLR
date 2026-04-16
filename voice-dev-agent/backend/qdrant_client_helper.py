import os
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from langchain_community.vectorstores import Qdrant
from langchain_openai import OpenAIEmbeddings

qdrant_url = os.getenv("QDRANT_URL", ":memory:")
client = QdrantClient(qdrant_url)
COLLECTION_NAME = "codebase_context"

def initialize_qdrant():
    try:
        client.get_collection(COLLECTION_NAME)
    except Exception:
        # Default for text-embedding-ada-002
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
        )

initialize_qdrant()

def get_vector_store():
    # Attempting to load OpenAI Embeddings, requires OPENAI_API_KEY
    if not os.getenv("OPENAI_API_KEY"):
        return None
    embeddings = OpenAIEmbeddings()
    return Qdrant(
        client=client,
        collection_name=COLLECTION_NAME,
        embeddings=embeddings
    )

def search_codebase(query: str, k: int = 4):
    try:
        vector_store = get_vector_store()
        if not vector_store:
            return []
        docs = vector_store.similarity_search(query, k=k)
        return docs
    except Exception as e:
        print("Search error:", e)
        return []
