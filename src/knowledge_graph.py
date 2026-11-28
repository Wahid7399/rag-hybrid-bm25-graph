from collections import defaultdict
import re
from typing import Dict, List, Set, Tuple

import networkx as nx

from src.preprocessor import TextChunk


# Curated canonical domain entities for high-precision entity linking
CANONICAL_ENTITIES = [
    "Kubernetes", "Pod", "Deployment", "StatefulSet", "HPA", "VPA", "Karpenter",
    "Istio", "Envoy", "mTLS", "Zero Trust", "OAuth 2.0", "OpenID Connect", "JWT",
    "RBAC", "ABAC", "HashiCorp Vault", "SPIFFE",
    "OpenTelemetry", "Prometheus", "Grafana", "Jaeger", "Tempo", "Loki", "SLO", "SLI", "Error Budget",
    "Apache Kafka", "Kafka", "Schema Registry", "Apache Spark", "DuckDB", "Trino",
    "Apache Iceberg", "Delta Lake", "Parquet", "Medallion Architecture", "Bronze Layer",
    "Silver Layer", "Gold Layer", "Power BI",
    "RAG", "ChromaDB", "FAISS", "BM25", "GraphRAG", "Corrective RAG", "Self-RAG", "RRF",
    "Feast", "vLLM", "PagedAttention", "TensorRT-LLM", "Redis",
    "RPO", "RTO", "FinOps", "Spot Instances",
]


class KnowledgeGraphIndex:
    """
    Entity-Relation Knowledge Graph built with NetworkX.
    Supports seed entity linking and multi-hop graph traversal for GraphRAG.
    """

    def __init__(self) -> None:
        self.graph = nx.Graph()
        self.entity_to_chunks: Dict[str, Set[str]] = defaultdict(set)
        self.chunk_map: Dict[str, TextChunk] = {}

    @staticmethod
    def extract_entities(text: str) -> List[str]:
        """Extract canonical domain entities + capitalized technical terms from text."""
        found: Set[str] = set()
        lower_text = text.lower()
        for ent in CANONICAL_ENTITIES:
            if re.search(r"\b" + re.escape(ent.lower()) + r"\b", lower_text):
                found.add(ent)
        return sorted(found)

    def build(self, chunks: List[TextChunk]) -> Tuple[int, int]:
        """Construct entity co-occurrence graph and entity->chunk inverted index."""
        self.graph.clear()
        self.entity_to_chunks.clear()
        self.chunk_map = {c.chunk_id: c for c in chunks}

        for chunk in chunks:
            entities = self.extract_entities(f"{chunk.section}. {chunk.text}")
            for ent in entities:
                self.entity_to_chunks[ent].add(chunk.chunk_id)
                if not self.graph.has_node(ent):
                    self.graph.add_node(ent, chunk_count=0)
                self.graph.nodes[ent]["chunk_count"] += 1

            # Connect co-occurring entities within the same semantic section
            for i in range(len(entities)):
                for j in range(i + 1, len(entities)):
                    u, v = entities[i], entities[j]
                    if self.graph.has_edge(u, v):
                        self.graph[u][v]["weight"] += 1
                    else:
                        self.graph.add_edge(u, v, weight=1, relation="CO_OCCURS_WITH")

        return self.graph.number_of_nodes(), self.graph.number_of_edges()

    def search(
        self,
        query: str,
        top_k: int = 5,
        max_hops: int = 2,
    ) -> Tuple[List[Tuple[TextChunk, float]], List[str]]:
        """
        Link query to seed entities, traverse 1-to-max_hops neighbors,
        and score connected chunks by entity proximity.
        """
        seeds = self.extract_entities(query)
        if not seeds:
            return [], []

        chunk_scores: Dict[str, float] = defaultdict(float)
        graph_paths: List[str] = []

        for seed in seeds:
            if seed not in self.graph:
                continue
            # Direct seed entity chunks get highest weight (1.0)
            for cid in self.entity_to_chunks[seed]:
                chunk_scores[cid] += 1.0

            # Multi-hop BFS neighborhood traversal
            lengths = nx.single_source_shortest_path_length(self.graph, seed, cutoff=max_hops)
            for neighbor, dist in lengths.items():
                if dist == 0:
                    continue
                hop_decay = 0.5 / float(dist)
                edge_weight = self.graph[seed][neighbor]["weight"] if self.graph.has_edge(seed, neighbor) else 1
                for cid in self.entity_to_chunks[neighbor]:
                    chunk_scores[cid] += hop_decay * min(edge_weight, 3)

                if dist == 1 and len(graph_paths) < 8:
                    graph_paths.append(f"{seed} --[w={edge_weight}]--> {neighbor}")

        ranked = [
            (self.chunk_map[cid], round(score, 4))
            for cid, score in sorted(chunk_scores.items(), key=lambda x: x[1], reverse=True)
        ]
        return ranked[:top_k], graph_paths
