from dataclasses import dataclass
from typing import Dict, List

from src.bm25_index import OkapiBM25Index
from src.knowledge_graph import KnowledgeGraphIndex
from src.preprocessor import TextChunk


@dataclass
class HybridResult:
    chunk: TextChunk
    rrf_score: float
    bm25_rank: int | None
    graph_rank: int | None


class HybridGraphRetriever:
    """
    Combines Sparse Lexical Retrieval (Okapi BM25) and Knowledge Graph Traversal
    using Reciprocal Rank Fusion (RRF).
    """

    def __init__(self, rrf_k: int = 60) -> None:
        self.rrf_k = rrf_k
        self.bm25 = OkapiBM25Index()
        self.kg = KnowledgeGraphIndex()
        self.chunks: List[TextChunk] = []

    def index(self, chunks: List[TextChunk]) -> Dict[str, int]:
        """Build both BM25 inverted index and NetworkX Knowledge Graph."""
        self.chunks = chunks
        self.bm25.build(chunks)
        nodes, edges = self.kg.build(chunks)
        return {"chunks": len(chunks), "graph_nodes": nodes, "graph_edges": edges}

    def retrieve(self, query: str, top_k: int = 4) -> tuple[List[HybridResult], List[str]]:
        """Execute parallel BM25 + Graph search and fuse via RRF."""
        bm25_hits = self.bm25.search(query, top_k=top_k * 2)
        graph_hits, graph_paths = self.kg.search(query, top_k=top_k * 2, max_hops=2)

        rrf_scores: Dict[str, float] = {}
        chunk_lookup: Dict[str, TextChunk] = {}
        bm25_ranks: Dict[str, int] = {}
        graph_ranks: Dict[str, int] = {}

        for rank, (chunk, _) in enumerate(bm25_hits, start=1):
            chunk_lookup[chunk.chunk_id] = chunk
            bm25_ranks[chunk.chunk_id] = rank
            rrf_scores[chunk.chunk_id] = rrf_scores.get(chunk.chunk_id, 0.0) + 1.0 / (self.rrf_k + rank)

        for rank, (chunk, _) in enumerate(graph_hits, start=1):
            chunk_lookup[chunk.chunk_id] = chunk
            graph_ranks[chunk.chunk_id] = rank
            rrf_scores[chunk.chunk_id] = rrf_scores.get(chunk.chunk_id, 0.0) + 1.0 / (self.rrf_k + rank)

        fused = [
            HybridResult(
                chunk=chunk_lookup[cid],
                rrf_score=round(score, 5),
                bm25_rank=bm25_ranks.get(cid),
                graph_rank=graph_ranks.get(cid),
            )
            for cid, score in sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
        ]
        return fused[:top_k], graph_paths
