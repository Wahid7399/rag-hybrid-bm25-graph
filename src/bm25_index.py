import math
from typing import Dict, List, Tuple

from src.preprocessor import TextChunk, tokenize


class OkapiBM25Index:
    """Sparse lexical retriever implementing Okapi BM25 ranking."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.chunks: List[TextChunk] = []
        self.doc_freqs: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.term_freqs: List[Dict[str, int]] = []
        self.doc_lens: List[int] = []
        self.avgdl: float = 0.0

    def build(self, chunks: List[TextChunk]) -> None:
        """Index tokenized chunks into the BM25 inverted statistics."""
        self.chunks = chunks
        n_docs = len(chunks)
        if n_docs == 0:
            raise ValueError("Cannot build BM25 index from empty chunks.")

        self.doc_freqs.clear()
        self.term_freqs.clear()
        self.doc_lens.clear()

        for chunk in chunks:
            tf: Dict[str, int] = {}
            for tok in chunk.tokens:
                tf[tok] = tf.get(tok, 0) + 1
            self.term_freqs.append(tf)
            self.doc_lens.append(len(chunk.tokens))
            for tok in tf.keys():
                self.doc_freqs[tok] = self.doc_freqs.get(tok, 0) + 1

        self.avgdl = sum(self.doc_lens) / float(n_docs)
        self.idf = {
            term: math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            for term, df in self.doc_freqs.items()
        }

    def search(self, query: str, top_k: int = 5) -> List[Tuple[TextChunk, float]]:
        """Score all chunks against the query and return top-k (chunk, score)."""
        q_tokens = tokenize(query)
        scores: List[Tuple[TextChunk, float]] = []

        for idx, chunk in enumerate(self.chunks):
            tf_map = self.term_freqs[idx]
            dl = self.doc_lens[idx]
            score = 0.0
            for tok in q_tokens:
                if tok not in tf_map:
                    continue
                tf = tf_map[tok]
                idf = self.idf.get(tok, 0.0)
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / max(self.avgdl, 1e-9)))
                score += idf * ((tf * (self.k1 + 1.0)) / denom)
            if score > 0.0:
                scores.append((chunk, round(score, 4)))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]
