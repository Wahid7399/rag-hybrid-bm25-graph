from dataclasses import dataclass
from pathlib import Path
import re
from typing import List


TOKEN_RE = re.compile(r"[a-zA-Z0-9_+-]{2,}")

STOPWORDS = {
    "the", "and", "for", "that", "with", "this", "from", "are", "was", "were",
    "into", "such", "than", "then", "them", "they", "their", "have", "has",
    "had", "not", "but", "can", "will", "may", "also", "use", "used", "using",
    "when", "where", "which", "who", "what", "how", "why", "all", "each",
    "one", "two", "three", "more", "most", "other", "over", "between", "across",
}


def tokenize(text: str) -> List[str]:
    """Lowercase alphanumeric tokenizer with stopword removal."""
    return [t for t in TOKEN_RE.findall(text.lower()) if t not in STOPWORDS]


@dataclass
class TextChunk:
    chunk_id: str
    text: str
    source: str
    section: str
    tokens: List[str]


def load_chunks(docs_dir: str | Path) -> List[TextChunk]:
    """Load markdown documents and split into section-level semantic chunks."""
    docs_path = Path(docs_dir)
    if not docs_path.exists():
        raise FileNotFoundError(f"Documents directory not found: {docs_path}")

    chunks: List[TextChunk] = []
    files = sorted(list(docs_path.glob("*.md")) + list(docs_path.glob("*.txt")))

    for file_path in files:
        raw = file_path.read_text(encoding="utf-8")
        current_section = "Overview"
        buffer: List[str] = []
        idx = 0

        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("#"):
                if buffer:
                    text = " ".join(buffer).strip()
                    chunks.append(
                        TextChunk(
                            chunk_id=f"{file_path.stem}__sec_{idx}",
                            text=text,
                            source=file_path.name,
                            section=current_section,
                            tokens=tokenize(f"{current_section} {text}"),
                        )
                    )
                    idx += 1
                    buffer = []
                current_section = stripped.lstrip("# ").strip()
            else:
                buffer.append(stripped)

        if buffer:
            text = " ".join(buffer).strip()
            chunks.append(
                TextChunk(
                    chunk_id=f"{file_path.stem}__sec_{idx}",
                    text=text,
                    source=file_path.name,
                    section=current_section,
                    tokens=tokenize(f"{current_section} {text}"),
                )
            )

    return chunks
