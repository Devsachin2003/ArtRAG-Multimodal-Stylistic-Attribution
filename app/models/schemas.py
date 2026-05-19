from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    reset_collection: bool = Field(
        default=False,
        description="Drop and recreate the collection before ingesting",
    )


class IngestResponse(BaseModel):
    documents_ingested: int
    chunks_created: int
    collection_name: str


class RetrievedMatch(BaseModel):
    content: str
    metadata: Dict[str, Any]
    score: Optional[float] = None


class AnalyzeResponse(BaseModel):
    image_description: str
    query_text: str
    matches: List[RetrievedMatch]


class HealthResponse(BaseModel):
    status: str
    collection: str
    document_count: Optional[int] = None
