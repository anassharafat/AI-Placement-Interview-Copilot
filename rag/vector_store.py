import os
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from rag.embedding import GeminiEmbeddings
from config import FAISS_INDEX_PATH

class VectorDB:
    """Manages the FAISS local Vector DB for semantic search over resumes & transcripts."""
    def __init__(self, api_key: str = None):
        self.embeddings = GeminiEmbeddings(api_key=api_key)
        self.db = None
        self.load_index()

    def load_index(self):
        """Loads FAISS index from disk if it exists."""
        if os.path.exists(self.get_index_file_path()):
            try:
                # Set allow_dangerous_deserialization=True as it's a local trusted file
                self.db = FAISS.load_local(
                    FAISS_INDEX_PATH, 
                    self.embeddings, 
                    allow_dangerous_deserialization=True
                )
            except Exception as e:
                print(f"Failed to load FAISS index: {e}. Initializing a new database.")
                self.db = None

    def get_index_file_path(self):
        return os.path.join(FAISS_INDEX_PATH, "index.faiss")

    def save_index(self):
        """Saves current FAISS index onto the disk."""
        if self.db:
            os.makedirs(FAISS_INDEX_PATH, exist_ok=True)
            self.db.save_local(FAISS_INDEX_PATH)

    def add_texts(self, texts: list[str], metadatas: list[dict] = None):
        """Tokenizes, embeds, and adds text documents to the index."""
        if not texts:
            return
        
        metadatas = metadatas or [{} for _ in range(len(texts))]
        docs = [
            Document(page_content=text, metadata=meta) 
            for text, meta in zip(texts, metadatas)
        ]
        
        if self.db is None:
            self.db = FAISS.from_documents(docs, self.embeddings)
        else:
            self.db.add_documents(docs)
            
        self.save_index()

    def similarity_search(self, query: str, k: int = 4, filter_meta: dict = None) -> list[Document]:
        """Performs semantic search query matching against index."""
        if self.db is None:
            return []
        try:
            docs = self.db.similarity_search(query, k=k)
            # Apply metadata filter if specified
            if filter_meta:
                filtered = []
                for doc in docs:
                    match = True
                    for key, val in filter_meta.items():
                        if doc.metadata.get(key) != val:
                            match = False
                            break
                    if match:
                        filtered.append(doc)
                return filtered
            return docs
        except Exception as e:
            print(f"Similarity search error: {e}")
            return []
            
    def clear_database(self):
        """Clears index and deletes stored file structure."""
        self.db = None
        if os.path.exists(self.get_index_file_path()):
            try:
                os.remove(self.get_index_file_path())
                os.remove(os.path.join(FAISS_INDEX_PATH, "index.pkl"))
            except Exception as e:
                print(f"Failed to delete FAISS index files: {e}")
