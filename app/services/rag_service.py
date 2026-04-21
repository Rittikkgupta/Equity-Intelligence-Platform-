import os
from importlib import import_module


class RAGDependencyError(RuntimeError):
    """Raised when optional RAG dependencies are unavailable."""
    pass

class RAGService:
    def __init__(self):
        self.vector_store_path = "data/faiss_index"
        self.embeddings = None
        self.vector_store = None

        if os.path.exists(self.vector_store_path):
            try:
                self._initialize_components()
                self.vector_store = self._faiss_class.load_local(
                    self.vector_store_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except RAGDependencyError:
                # Keep startup working even when optional RAG extras are missing.
                self.vector_store = None

    def _initialize_components(self):
        if self.embeddings is not None:
            return

        try:
            document_loaders = import_module("langchain_community.document_loaders")
            vectorstores = import_module("langchain_community.vectorstores")
            text_splitters = import_module("langchain_text_splitters")
            huggingface = import_module("langchain_huggingface")
        except ModuleNotFoundError as exc:
            missing_package = exc.name or "RAG dependency"
            raise RAGDependencyError(
                "RAG features require optional dependencies. "
                f"Install the missing package: {missing_package}"
            ) from exc

        self._pdf_loader_class = document_loaders.PyPDFLoader
        self._faiss_class = vectorstores.FAISS
        self._text_splitter_class = text_splitters.RecursiveCharacterTextSplitter
        self.embeddings = huggingface.HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )

    async def ingest_pdf(self, file_path: str):
        self._initialize_components()

        loader = self._pdf_loader_class(file_path)
        documents = loader.load()

        text_splitter = self._text_splitter_class(chunk_size=1000, chunk_overlap=100)
        chunks = text_splitter.split_documents(documents)

        if self.vector_store is None:
            self.vector_store = self._faiss_class.from_documents(chunks, self.embeddings)
        else:
            self.vector_store.add_documents(chunks)

        self.vector_store.save_local(self.vector_store_path)
        return len(chunks)

    async def query_documents(self, query: str, k: int = 3):
        self._initialize_components()

        if self.vector_store is None:
            return "No documents ingested yet."

        results = self.vector_store.similarity_search(query, k=k)
        context = "\n".join([res.page_content for res in results])
        return context

rag_service = RAGService()
