"""Simple TF-IDF retriever. Day 2: swap this for sentence-transformers + ChromaDB."""

from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def load_docs(folder: str) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8").strip() for p in sorted(Path(folder).glob("*.txt"))}


class Retriever:
    def __init__(self, docs: dict[str, str]):
        self.names = list(docs)
        self.texts = list(docs.values())
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(self.texts)

    def search(self, query: str, k: int = 2) -> list[tuple[str, str]]:
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        top = scores.argsort()[::-1][:k]
        return [(self.names[i], self.texts[i]) for i in top]
