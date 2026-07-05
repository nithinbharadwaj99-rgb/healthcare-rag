import os
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import CharacterTextSplitter
from database_loader import HealthcareDataLoader
from config import CHROMA_PERSIST_DIR, OLLAMA_EMBEDDING_MODEL, OLLAMA_API_BASE


class VectorStoreManager:
    """Manage vector database for healthcare data"""

    def __init__(self):
        self.embeddings = OllamaEmbeddings(
            model=OLLAMA_EMBEDDING_MODEL,
            base_url=OLLAMA_API_BASE,
        )
        self.persist_dir = CHROMA_PERSIST_DIR

    def create_vector_store(self, documents=None):
        """Create or load vector store"""

        if documents:
            print(f"Creating vector store with {len(documents)} documents...")

            text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
            chunks = text_splitter.split_documents(documents)

            print(f"Split into {len(chunks)} chunks")

            vector_store = Chroma.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                persist_directory=self.persist_dir,
            )

            print(f"Vector store saved to {self.persist_dir}")
            return vector_store

        elif os.path.exists(self.persist_dir):
            print("Loading existing vector store...")
            vector_store = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings,
            )
            print(f"Loaded vector store with {vector_store._collection.count()} documents")
            return vector_store

        else:
            print("No documents provided and no existing vector store found")
            return None

    def search(self, vector_store, query, k=5):
        """Search vector store for similar documents"""
        return vector_store.similarity_search(query, k=k)


if __name__ == "__main__":
    print("Loading data from PostgreSQL...")
    loader = HealthcareDataLoader()
    documents = loader.load_all_data()

    print("\nCreating vector store...")
    manager = VectorStoreManager()
    vector_store = manager.create_vector_store(documents)

    print("\nTesting search functionality...")
    query = "patients with high billing amounts"
    results = manager.search(vector_store, query, k=3)

    print(f"\nTop results for query: '{query}'")
    for i, doc in enumerate(results, 1):
        print(f"\n{i}. {doc.page_content[:200]}...")
