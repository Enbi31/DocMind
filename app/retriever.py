import re
from rank_bm25 import BM25Okapi


def tokenize(text: str) -> list[str]:
    """Simple lowercase alphanumeric tokenizer for BM25."""
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25Retriever:
    """
    Lightweight keyword-based retriever using BM25.
    Chosen over dense vector embeddings to stay under 4 GB RAM without a GPU.
    """

    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        self.tokenized_corpus = [tokenize(c["text"]) for c in chunks]
        self.bm25 = BM25Okapi(self.tokenized_corpus) if chunks else None

    def retrieve(self, query: str, top_k: int = 3, min_score: float = 1.0) -> list[dict]:
        """
        Return top_k chunks whose BM25 score meets min_score.
        If nothing meets min_score, returns an empty list to trigger abstention.
        """
        if not self.bm25 or not query.strip():
            return []

        tokenized_query = tokenize(query)
        if not tokenized_query:
            return []

        scores = self.bm25.get_scores(tokenized_query)
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        results = []
        for idx in ranked_indices[:top_k]:
            score = float(scores[idx])
            if score >= min_score:
                chunk = self.chunks[idx]
                results.append({
                    "chunk_id": chunk.get("chunk_id", idx),
                    "page": chunk["page"],
                    "text": chunk["text"],
                    "score": round(score, 3)
                })

        return results