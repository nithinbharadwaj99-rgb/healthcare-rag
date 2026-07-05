import os
from langchain_ollama import OllamaLLM
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from vector_store import VectorStoreManager
from database_loader import HealthcareDataLoader
from config import OLLAMA_MODEL, OLLAMA_API_BASE


class HealthcareRAGChain:
    """RAG chain for healthcare Q&A"""

    def __init__(self):
        print("Initializing Healthcare RAG System...\n")

        print("1. Initializing Mistral LLM...")
        self.llm = OllamaLLM(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_API_BASE,
            temperature=0.7,
        )
        print("   Mistral initialized\n")

        print("2. Loading vector store...")
        self.vector_manager = VectorStoreManager()

        if not os.path.exists(self.vector_manager.persist_dir):
            print("   Vector store not found, creating new one...")
            loader = HealthcareDataLoader()
            documents = loader.load_all_data()
            self.vector_store = self.vector_manager.create_vector_store(documents)
        else:
            self.vector_store = self.vector_manager.create_vector_store()

        print("   Vector store loaded\n")

        print("3. Creating RAG chain...")
        self.qa_chain = self._create_qa_chain()
        print("   RAG chain created\n")

        print("=" * 60)
        print("Healthcare RAG System Ready!")
        print("=" * 60)

    def _create_qa_chain(self):
        """Create RetrievalQA chain"""

        custom_prompt = PromptTemplate(
            template="""You are a helpful healthcare data analyst.

Based on the following healthcare data context, answer the user's question accurately and clearly.

Context:
{context}

Question: {question}

Answer: Please provide a detailed answer based on the context provided. If the information is not in the context, say "I don't have that information in the database."
""",
            input_variables=["context", "question"],
        )

        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(search_kwargs={"k": 5}),
            chain_type_kwargs={"prompt": custom_prompt},
            return_source_documents=True,
        )

        return qa_chain

    def query(self, question):
        """Query the RAG system"""
        print(f"\nQuestion: {question}\n")
        print("Processing...\n")

        result = self.qa_chain.invoke({"query": question})

        answer = result["result"]
        source_documents = result.get("source_documents", [])

        return {"answer": answer, "sources": source_documents}

    def display_result(self, result):
        """Display formatted result"""
        print("=" * 60)
        print("ANSWER:")
        print("=" * 60)
        print(result["answer"])

        print("\n" + "=" * 60)
        print("SOURCE DOCUMENTS:")
        print("=" * 60)
        for i, doc in enumerate(result["sources"], 1):
            print(f"\n{i}. {doc.metadata}")
            print(f"   {doc.page_content[:150]}...")


if __name__ == "__main__":
    rag = HealthcareRAGChain()

    queries = [
        "Show me high-cost patients",
        "What are the common diagnoses?",
        "Which departments have the most admissions?",
        "Tell me about patients over 60 years old",
        "What's the status of recent admissions?",
    ]

    print("\n" + "=" * 60)
    print("RUNNING SAMPLE QUERIES")
    print("=" * 60)

    for query in queries[:2]:
        result = rag.query(query)
        rag.display_result(result)
        print("\n")
