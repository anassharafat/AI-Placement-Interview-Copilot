from typing import List
from langchain_core.embeddings import Embeddings
import google.generativeai as genai
from config import GEMINI_API_KEY, EMBEDDING_MODEL

class GeminiEmbeddings(Embeddings):
    """Custom LangChain Embeddings wrapper for Google Gemini's Embedding Model."""
    def __init__(self, api_key: str = None, model: str = EMBEDDING_MODEL):
        self.api_key = api_key or GEMINI_API_KEY
        self.model = model
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if not self.api_key:
            # Return fallback vectors to keep system runnable without API keys
            return [[0.0] * 768 for _ in texts]
        try:
            # Gemini embed content supports bulk listing
            result = genai.embed_content(
                model=self.model,
                contents=texts,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            print(f"Embedding error: {e}. Falling back to blank embeddings.")
            return [[0.0] * 768 for _ in texts]

    def embed_query(self, text: str) -> List[float]:
        if not self.api_key:
            return [0.0] * 768
        try:
            result = genai.embed_content(
                model=self.model,
                contents=text,
                task_type="retrieval_query"
            )
            # When text is a single string, the result contains a single vector
            return result['embedding']
        except Exception as e:
            print(f"Embedding query error: {e}. Falling back to blank embedding.")
            return [0.0] * 768
