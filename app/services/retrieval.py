from __future__ import annotations

from typing import List, Optional, Tuple

from langchain_chroma import Chroma

from app.config import Settings
from app.db.chroma_setup import get_vector_store
from app.models.schemas import RetrievedMatch
from app.services.agent import VisionAnalysisAgent


class ArtRetrievalService:
    def __init__(
        self,
        settings: Settings,
        vision_agent: VisionAnalysisAgent,
        vector_store: Optional[Chroma] = None,
    ) -> None:
        self._settings = settings
        self._vision = vision_agent
        self._store = vector_store or get_vector_store(settings)

    async def analyze_and_retrieve(
        self,
        image_bytes: bytes,
        mime_type: str = "image/jpeg",
        top_k: Optional[int] = None,
    ) -> Tuple[str, str, List[RetrievedMatch]]:
        description = await self._vision.analyze_image(image_bytes, mime_type=mime_type)
        query_text = VisionAnalysisAgent.build_retrieval_query(description)

        k = top_k or self._settings.retrieval_top_k
        results = self._store.similarity_search_with_score(query_text, k=k)

        matches: List[RetrievedMatch] = []
        for doc, score in results:
            matches.append(
                RetrievedMatch(
                    content=doc.page_content,
                    metadata=dict(doc.metadata),
                    score=float(score),
                )
            )
        return description, query_text, matches
