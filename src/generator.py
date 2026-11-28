import os
import re
from typing import List

from src.hybrid_retriever import HybridResult
from src.preprocessor import tokenize


def _build_prompt(query: str, results: List[HybridResult], graph_paths: List[str]) -> str:
    context_block = "\n\n".join(
        f"[{i+1}] Source: {r.chunk.source} | Section: {r.chunk.section} (RRF={r.rrf_score})\n{r.chunk.text}"
        for i, r in enumerate(results)
    )
    graph_block = "\n".join(f"- {p}" for p in graph_paths) if graph_paths else "None"
    return (
        "You are a precise technical assistant. Answer the question using ONLY the "
        "retrieved context and Knowledge Graph relationships below. Cite sources inline "
        "as [Source: filename].\n\n"
        f"Knowledge Graph Paths:\n{graph_block}\n\n"
        f"Retrieved Passages:\n{context_block}\n\n"
        f"Question: {query}\nAnswer:"
    )


def _offline_synthesize(query: str, results: List[HybridResult], graph_paths: List[str]) -> str:
    """Deterministic grounded synthesizer combining RRF chunks and Graph relationships."""
    if not results:
        return "No relevant passages or graph entities were found."

    q_tokens = set(tokenize(query))
    scored = []
    seen = set()

    for res in results:
        for sent in re.split(r"(?<=[.!?])\s+", res.chunk.text):
            s_clean = sent.strip()
            if not s_clean or s_clean in seen:
                continue
            seen.add(s_clean)
            overlap = len(q_tokens & set(tokenize(s_clean)))
            scored.append((overlap * 1.5 + res.rrf_score * 50.0, s_clean, res.chunk.source, res.chunk.section))

    scored.sort(key=lambda x: x[0], reverse=True)
    lines = ["Based on Hybrid BM25 + Knowledge Graph (RRF) retrieval:"]
    for _, sent, src, sec in scored[:4]:
        lines.append(f"- {sent} [Source: {src} | {sec}]")

    if graph_paths:
        lines.append("Related Knowledge Graph Connections:")
        for path in graph_paths[:4]:
            lines.append(f"  * {path}")
    return "\n".join(lines)


def generate_answer(
    query: str,
    results: List[HybridResult],
    graph_paths: List[str],
    provider: str = "auto",
) -> str:
    """Generate a grounded response using OpenAI, Gemini, or offline synthesis."""
    prompt = _build_prompt(query, results, graph_paths)

    if provider in ("auto", "openai") and os.getenv("OPENAI_API_KEY"):
        try:
            from openai import OpenAI

            client = OpenAI()
            resp = client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            return resp.choices[0].message.content or ""
        except Exception as exc:
            if provider == "openai":
                raise RuntimeError(f"OpenAI generation failed: {exc}") from exc

    if provider in ("auto", "gemini") and os.getenv("GEMINI_API_KEY"):
        try:
            import google.generativeai as genai

            genai.configure(api_key=os.environ["GEMINI_API_KEY"])
            model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-2.0-flash"))
            resp = model.generate_content(prompt)
            return resp.text or ""
        except Exception as exc:
            if provider == "gemini":
                raise RuntimeError(f"Gemini generation failed: {exc}") from exc

    return _offline_synthesize(query, results, graph_paths)
