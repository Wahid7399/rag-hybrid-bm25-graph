# Hybrid Sparse-Graph RAG (Okapi BM25 + NetworkX Knowledge Graph + RRF)

Implementation 2 of 2 for the Retrieval-Augmented Generation (RAG) practical assignment. This repository demonstrates a **Hybrid Sparse + Knowledge Graph RAG** architecture that fuses lexical retrieval (**Okapi BM25**) with **Multi-Hop Knowledge Graph Traversal** (**NetworkX**) via **Reciprocal Rank Fusion (RRF)**.

## Architecture & Approach

```
Markdown Docs (data/docs/)
   │
   ▼  [1. Section-Level Preprocessor & Tokenizer]
   ├──────────────────────────────────────────┐
   ▼                                          ▼
[2a. Okapi BM25 Sparse Index]     [2b. NetworkX Knowledge Graph]
Exact Lexical Term Matching       Entity Linking + 2-Hop Traversal
   │                                          │
   └──────────────────┬───────────────────────┘
                      ▼
       [3. Reciprocal Rank Fusion (k=60)]
       Unified Ranked Passages + Graph Paths
                      │
                      ▼
       [4. Grounded Generator (OpenAI / Gemini / Offline Synthesizer)]
       Cited Answer + Knowledge Graph Provenance
```

### Key Features
- **Okapi BM25 Lexical Index** (`src/bm25_index.py`): Pure-Python BM25 (`k1=1.5, b=0.75`) for exact keyword, acronym (`RPO`, `RTO`, `mTLS`, `HPA`), and technical term matching.
- **Entity-Relation Knowledge Graph** (`src/knowledge_graph.py`): Extracts canonical technical entities, builds a weighted co-occurrence graph in `networkx`, and performs 2-hop BFS traversal to surface cross-document relationships.
- **Reciprocal Rank Fusion (RRF)** (`src/hybrid_retriever.py`): Combines BM25 and Graph rankings without score calibration (`1 / (60 + rank)`).
- **Grounded Generation with Graph Provenance** (`src/generator.py`): Supports `OPENAI_API_KEY`, `GEMINI_API_KEY`, or deterministic offline synthesis with `[Source: ...]` citations and graph traversal paths.

## Project Structure

```
rag-hybrid-bm25-graph/
├── data/docs/              # 8-document Enterprise Cloud & AI Knowledge Base
├── src/
│   ├── preprocessor.py     # Section-level chunker & tokenizer
│   ├── bm25_index.py       # Okapi BM25 sparse retriever
│   ├── knowledge_graph.py  # NetworkX entity-relation graph & BFS traversal
│   ├── hybrid_retriever.py # RRF fusion of BM25 + Graph results
│   └── generator.py        # Grounded response generator (LLM + offline fallback)
├── tests/test_hybrid_rag.py
├── demo.py
├── requirements.txt
└── README.md
```

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/Wahid7399/rag-hybrid-bm25-graph.git
   cd rag-hybrid-bm25-graph
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. *(Optional)* **Configure an LLM API key** (`OPENAI_API_KEY` or `GEMINI_API_KEY`). If omitted, the built-in offline synthesizer runs automatically.

## Execution Steps

- **Run the end-to-end demo:**
  ```bash
  python demo.py
  ```

- **Run a custom multi-hop query:**
  ```bash
  python demo.py --query "How does Apache Kafka connect to the Medallion Architecture?" --top-k 3
  ```

- **Run in interactive Q&A mode:**
  ```bash
  python demo.py --interactive
  ```

- **Run the test suite:**
  ```bash
  python -m unittest discover -s tests -v
  ```
