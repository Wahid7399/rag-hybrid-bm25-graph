# Retrieval-Augmented Generation (RAG) & LLM Systems

## Why RAG?
Large Language Models (LLMs) store parametric knowledge in their weights, which becomes stale after training and is prone to hallucinations on domain-specific facts. Retrieval-Augmented Generation (RAG) grounds LLM outputs by retrieving relevant passages from an external knowledge base at inference time.

## Document Processing & Chunking
Effective RAG begins with clean document ingestion:
- **Fixed-Size vs. Sentence-Aware Chunking**: Splitting text at sentence or paragraph boundaries with a 15–20% sliding overlap preserves semantic coherence across chunk borders.
- **Metadata Enrichment**: Attaching source filename, section title, and timestamps enables filtered retrieval and verifiable citations.

## Indexing & Retrieval Paradigms
- **Dense Vector Retrieval**: Embeds chunks into continuous vector spaces using bi-encoders or LSA/SVD projections and indexes them in vector stores such as ChromaDB, FAISS, or Qdrant using HNSW (Hierarchical Navigable Small World) graphs for fast cosine similarity search.
- **Sparse Lexical Retrieval (BM25)**: Computes TF-IDF weighted term-matching scores, excelling on exact acronyms, error codes, and proper nouns.
- **Hybrid Retrieval + RRF**: Combines dense and sparse rankings via Reciprocal Rank Fusion (RRF) with constant k=60.
- **GraphRAG**: Extracts entity-relation triples into a Knowledge Graph to support multi-hop reasoning across documents.

## Hallucination Mitigation
Ground answers strictly in retrieved context, enforce inline source citations (e.g., `[Source: doc_name]`), and apply Corrective RAG (CRAG) evaluators or Self-RAG reflection checks when retrieval confidence is low.
