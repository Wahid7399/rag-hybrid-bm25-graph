import argparse
from pathlib import Path

from src.generator import generate_answer
from src.hybrid_retriever import HybridGraphRetriever
from src.preprocessor import load_chunks


DEFAULT_QUERIES = [
    "How do Istio, mTLS, and OpenTelemetry work together in Kubernetes?",
    "How does Apache Kafka connect to the Medallion Architecture and Power BI?",
    "What is the difference between RPO and RTO in Disaster Recovery?",
    "How do BM25, RRF, and GraphRAG mitigate RAG limitations?",
]


def run_query(query: str, retriever: HybridGraphRetriever, top_k: int = 3, provider: str = "auto") -> None:
    print("=" * 74)
    print(f"QUERY: {query}")
    print("-" * 74)

    results, graph_paths = retriever.retrieve(query, top_k=top_k)
    print("FUSED RESULTS (BM25 + Knowledge Graph via RRF):")
    for i, res in enumerate(results, start=1):
        preview = res.chunk.text[:135].replace("\n", " ") + ("..." if len(res.chunk.text) > 135 else "")
        print(
            f"  [{i}] {res.chunk.chunk_id} | rrf={res.rrf_score:.5f} "
            f"(bm25_rank={res.bm25_rank}, graph_rank={res.graph_rank})"
        )
        print(f"      {res.chunk.source} ({res.chunk.section}): {preview}")

    if graph_paths:
        print("\nGRAPH TRAVERSAL PATHS:")
        for p in graph_paths[:5]:
            print(f"  -> {p}")

    print("\nGENERATED RESPONSE:")
    print(generate_answer(query, results, graph_paths, provider=provider))
    print("=" * 74 + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Hybrid BM25 + Knowledge Graph RAG Demo")
    parser.add_argument("--docs", default="data/docs", help="Path to document directory")
    parser.add_argument("--top-k", type=int, default=3, help="Number of fused chunks to retrieve")
    parser.add_argument("--query", type=str, default=None, help="Run a single custom query")
    parser.add_argument("--provider", default="auto", choices=["auto", "openai", "gemini", "extractive"])
    parser.add_argument("--interactive", action="store_true", help="Interactive Q&A loop")
    args = parser.parse_args()

    chunks = load_chunks(Path(args.docs))
    retriever = HybridGraphRetriever(rrf_k=60)
    stats = retriever.index(chunks)
    print(
        f"[1/2] Indexed {stats['chunks']} chunks into Okapi BM25 & Knowledge Graph "
        f"({stats['graph_nodes']} entities, {stats['graph_edges']} edges)."
    )
    print("[2/2] Running Hybrid RRF retrieval & generation...\n")

    if args.interactive:
        while True:
            try:
                q = input("Ask a question (or 'exit'): ").strip()
            except EOFError:
                break
            if not q or q.lower() in {"exit", "quit"}:
                break
            run_query(q, retriever, top_k=args.top_k, provider=args.provider)
    elif args.query:
        run_query(args.query, retriever, top_k=args.top_k, provider=args.provider)
    else:
        for q in DEFAULT_QUERIES:
            run_query(q, retriever, top_k=args.top_k, provider=args.provider)


if __name__ == "__main__":
    main()
