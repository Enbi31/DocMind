import os
import time
import psutil
from app.pdf_processor import extract_pages, create_chunks
from app.retriever import BM25Retriever
from app.llm_client import LocalLLMClient

ABSTAIN_MSG = "The provided document does not contain enough information to answer this question."


def get_memory_mb() -> float:
    """Return current Python process RSS memory usage in MB."""
    process = psutil.Process(os.getpid())
    return round(process.memory_info().rss / (1024 * 1024), 2)


class QAService:
    """
    Coordinates PDF indexing, BM25 retrieval, local LLM generation, and telemetry.
    """

    def __init__(self, chunk_size: int = 600, overlap: int = 100):
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.llm_client = LocalLLMClient()
        self.retriever: BM25Retriever | None = None
        self.document_name: str | None = None
        self.total_pages: int = 0
        self.total_chunks: int = 0

    def load_pdf(self, pdf_path: str, chunk_size: int | None = None, overlap: int | None = None) -> dict:
        if chunk_size is not None:
            self.chunk_size = chunk_size
        if overlap is not None:
            self.overlap = overlap

        start_time = time.perf_counter()
        pages = extract_pages(pdf_path)
        chunks = create_chunks(pages, chunk_size=self.chunk_size, overlap=self.overlap)
        self.retriever = BM25Retriever(chunks)
        self.document_name = os.path.basename(pdf_path)
        self.total_pages = len(pages)
        self.total_chunks = len(chunks)
        elapsed = round(time.perf_counter() - start_time, 3)

        return {
            "document": self.document_name,
            "pages_indexed": self.total_pages,
            "chunks_created": self.total_chunks,
            "index_time_sec": elapsed,
            "memory_mb": get_memory_mb()
        }

    def get_status(self) -> dict:
        return {
            "indexed": self.retriever is not None,
            "document": self.document_name,
            "pages_indexed": self.total_pages,
            "chunks_created": self.total_chunks,
            "chunk_size": self.chunk_size,
            "memory_mb": get_memory_mb()
        }

    def ask(self, question: str, top_k: int = 3, min_score: float = 1.5) -> dict:
        if self.retriever is None:
            raise RuntimeError("No document indexed. Upload or load a PDF first.")

        start_time = time.perf_counter()
        retrieved = self.retriever.retrieve(question, top_k=top_k, min_score=min_score)

        if not retrieved:
            elapsed = round(time.perf_counter() - start_time, 3)
            return {
                "question": question,
                "answer": ABSTAIN_MSG,
                "source_pages": [],
                "passages": [],
                "abstained": True,
                "response_time_sec": elapsed,
                "memory_mb": get_memory_mb()
            }

        answer = self.llm_client.generate_answer(question, retrieved)
        elapsed = round(time.perf_counter() - start_time, 3)
        source_pages = sorted(list({c["page"] for c in retrieved}))
        abstained = "does not contain enough information" in answer.lower()

        return {
            "question": question,
            "answer": answer,
            "source_pages": [] if abstained else source_pages,
            "passages": retrieved,
            "abstained": abstained,
            "response_time_sec": elapsed,
            "memory_mb": get_memory_mb()
        }