from __future__ import annotations

from typing import Optional

import chromadb
from chromadb.api import ClientAPI
from chromadb.api.models.Collection import Collection
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings
from langchain_mistralai import MistralAIEmbeddings
from langchain_openai import OpenAIEmbeddings

from app.config import LLMProvider, Settings


def get_chroma_client(settings: Settings) -> ClientAPI:
    settings.chroma_persist_dir.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(settings.chroma_persist_dir))


def get_or_create_collection(
    client: ClientAPI,
    settings: Settings,
) -> Collection:
    return client.get_or_create_collection(name=settings.chroma_collection_name)


def get_embeddings(settings: Settings) -> Embeddings:
    if settings.llm_provider == LLMProvider.MISTRAL:
        return MistralAIEmbeddings(
            model=settings.embedding_model,
            api_key=settings.mistral_api_key,
        )
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        api_key=settings.openai_api_key,
    )


def get_vector_store(
    settings: Settings,
    embeddings: Optional[Embeddings] = None,
) -> Chroma:
    emb = embeddings or get_embeddings(settings)
    return Chroma(
        collection_name=settings.chroma_collection_name,
        embedding_function=emb,
        persist_directory=str(settings.chroma_persist_dir),
    )


def reset_collection(settings: Settings) -> None:
    client = get_chroma_client(settings)
    try:
        client.delete_collection(settings.chroma_collection_name)
    except (ValueError, chromadb.errors.NotFoundError):
        pass
    get_or_create_collection(client, settings)


def collection_document_count(settings: Settings) -> Optional[int]:
    client = get_chroma_client(settings)
    try:
        col = client.get_collection(settings.chroma_collection_name)
        return col.count()
    except Exception:
        return None
