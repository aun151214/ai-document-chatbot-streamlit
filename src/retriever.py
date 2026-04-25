from __future__ import annotations

from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class RetrievedChunk:
    rank: int
    score: float
    text: str


class TfidfRetriever:
    """Simple retrieval engine using TF-IDF and cosine similarity."""

    def __init__(self, chunks: list[str]) -> None:
        if not chunks:
            raise ValueError("At least one text chunk is required")

        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.chunk_matrix = self.vectorizer.fit_transform(chunks)

    def search(self, query: str, top_k: int = 4) -> list[RetrievedChunk]:
        if not query.strip():
            return []

        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.chunk_matrix).flatten()
        top_indices = similarities.argsort()[::-1][:top_k]

        results: list[RetrievedChunk] = []
        for rank, index in enumerate(top_indices, start=1):
            score = float(similarities[index])
            if score > 0:
                results.append(RetrievedChunk(rank=rank, score=score, text=self.chunks[index]))

        return results
