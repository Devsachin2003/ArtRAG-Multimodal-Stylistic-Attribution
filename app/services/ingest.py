from __future__ import annotations

import json
from pathlib import Path
from typing import Any, List, Optional, Tuple

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import Settings
from app.db.chroma_setup import get_vector_store, reset_collection


def load_corpus_documents(corpus_path: Path) -> List[Document]:
    if not corpus_path.exists():
        raise FileNotFoundError(f"Corpus not found: {corpus_path}")

    raw: List[dict] = json.loads(corpus_path.read_text(encoding="utf-8"))
    documents: List[Document] = []
    for item in raw:
        text = item.get("text", "").strip()
        if not text:
            continue
        metadata = {k: v for k, v in item.items() if k != "text" and v is not None}
        metadata = {
            k: str(v) if not isinstance(v, (str, int, float, bool)) else v
            for k, v in metadata.items()
        }
        documents.append(Document(page_content=text, metadata=metadata))
    return documents


def ingest_corpus(
    settings: Settings,
    *,
    reset: bool = False,
    corpus_path: Optional[Path] = None,
) -> Tuple[int, int]:
    path = corpus_path or settings.sample_corpus_path
    source_docs = load_corpus_documents(path)
    if not source_docs:
        return 0, 0

    if reset:
        reset_collection(settings)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(source_docs)

    vector_store: Chroma = get_vector_store(settings)
    vector_store.add_documents(chunks)

    return len(source_docs), len(chunks)
