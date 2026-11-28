import unittest
from pathlib import Path

from src.generator import generate_answer
from src.hybrid_retriever import HybridGraphRetriever
from src.preprocessor import load_chunks


class TestHybridGraphRAG(unittest.TestCase):
    def setUp(self) -> None:
        docs_dir = Path(__file__).resolve().parent.parent / "data" / "docs"
        self.chunks = load_chunks(docs_dir)
        self.retriever = HybridGraphRetriever(rrf_k=60)
        self.stats = self.retriever.index(self.chunks)

    def test_index_builds_bm25_and_graph(self) -> None:
        self.assertGreater(self.stats["chunks"], 15)
        self.assertGreater(self.stats["graph_nodes"], 15)
        self.assertGreater(self.stats["graph_edges"], 20)

    def test_hybrid_rrf_and_graph_paths(self) -> None:
        results, paths = self.retriever.retrieve(
            "How do Istio, mTLS, and OpenTelemetry connect?", top_k=3
        )
        self.assertEqual(len(results), 3)
        self.assertGreater(len(paths), 0)
        self.assertTrue(any(r.bm25_rank is not None and r.graph_rank is not None for r in results))

        answer = generate_answer(
            "How do Istio, mTLS, and OpenTelemetry connect?",
            results,
            paths,
            provider="extractive",
        )
        self.assertIn("[Source:", answer)
        self.assertIn("Related Knowledge Graph Connections:", answer)


if __name__ == "__main__":
    unittest.main()
