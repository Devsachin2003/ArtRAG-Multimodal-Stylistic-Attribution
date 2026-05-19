from functools import lru_cache

from fastapi import Depends
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

from app.config import Settings, get_settings
from app.db.chroma_setup import get_embeddings, get_vector_store
from app.services.agent import VisionAnalysisAgent
from app.services.retrieval import ArtRetrievalService


@lru_cache
def get_cached_embeddings() -> Embeddings:
    # Use the cached Settings from get_settings() (lru_cache) rather than
    # accepting it as a dependency (Settings is unhashable and breaks lru_cache).
    settings = get_settings()
    return get_embeddings(settings)


def get_vector_store_dep(
    settings: Settings = Depends(get_settings),
    embeddings: Embeddings = Depends(get_cached_embeddings),
) -> Chroma:
    return get_vector_store(settings, embeddings=embeddings)


def get_vision_agent(settings: Settings = Depends(get_settings)) -> VisionAnalysisAgent:
    return VisionAnalysisAgent(settings)


def get_retrieval_service(
    settings: Settings = Depends(get_settings),
    vision_agent: VisionAnalysisAgent = Depends(get_vision_agent),
    vector_store: Chroma = Depends(get_vector_store_dep),
) -> ArtRetrievalService:
    return ArtRetrievalService(settings, vision_agent, vector_store=vector_store)
