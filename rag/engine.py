"""Small retrieval-augmented generation (RAG) engine.

Steps: load documents -> split into overlapping chunks -> index with TF-IDF
-> retrieve the most relevant chunks for a question -> ask Claude to answer
using only those chunks, with numbered citations.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DEFAULT_MODEL = "claude-haiku-5-5"


@dataclass
class Chunk:
    source: str
    text: str


def read_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    return path.read_text(encoding="utf-8", errors="ignore")


def split_text(text: str, source: str, size: int = 900, overlap: int = 150) -> list[Chunk]:
    """Split on paragraphs, then pack paragraphs into chunks of about `size` characters."""
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, buf = [], ""
    for p in paras:
        if len(buf) + len(p) > size and buf:
            chunks.append(Chunk(source, buf.strip()))
            buf = buf[-overlap:]
        buf += "\n\n" + p
    if buf.strip():
        chunks.append(Chunk(source, buf.strip()))
    return chunks


class RagIndex:
    def __init__(self, chunks: list[Chunk]):
        if not chunks:
            raise ValueError("No document text found to index.")
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english",
                                          sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform([c.text for c in chunks])

    @classmethod
    def from_folder(cls, folder: str | Path, extra_files: list[tuple[str, bytes]] | None = None):
        chunks: list[Chunk] = []
        folder = Path(folder)
        for path in sorted(folder.glob("*")):
            if path.suffix.lower() in {".md", ".txt", ".pdf"} and path.name.lower() != "readme.md":
                chunks += split_text(read_file(path), path.name)
        for name, data in extra_files or []:
            tmp = Path("/tmp") / name
            tmp.write_bytes(data)
            chunks += split_text(read_file(tmp), name)
        return cls(chunks)

    def search(self, question: str, k: int = 5) -> list[tuple[Chunk, float]]:
        scores = cosine_similarity(self.vectorizer.transform([question]), self.matrix)[0]
        best = scores.argsort()[::-1][:k]
        return [(self.chunks[i], float(scores[i])) for i in best if scores[i] > 0]


def build_prompt(question: str, hits: list[tuple[Chunk, float]]) -> str:
    context = "\n\n".join(f"[{i}] (source: {c.source})\n{c.text}"
                          for i, (c, _) in enumerate(hits, 1))
    return (f"Context passages:\n\n{context}\n\n---\nQuestion: {question}\n\n"
            "Answer using ONLY the context passages. Cite passages like [1] or [2]. "
            "If the passages do not contain the answer, say so plainly and do not guess.")


def answer(question: str, hits: list[tuple[Chunk, float]], system_prompt: str,
           api_key: str | None = None, model: str = DEFAULT_MODEL) -> str:
    """Return Claude's grounded answer, or None if no API key is set."""
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    if not hits:
        return "I couldn't find anything relevant in the documents for that question."
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)
    msg = client.messages.create(
        model=model, max_tokens=700, system=system_prompt,
        messages=[{"role": "user", "content": build_prompt(question, hits)}],
    )
    return "".join(block.text for block in msg.content if block.type == "text")
