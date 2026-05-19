from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.config import Settings, get_settings
from app.db.chroma_setup import collection_document_count
from app.dependencies import get_retrieval_service
from app.models.schemas import (
    AnalyzeResponse,
    HealthResponse,
    IngestRequest,
    IngestResponse,
)
from app.services.ingest import ingest_corpus
from app.services.retrieval import ArtRetrievalService

router = APIRouter()

ALLOWED_MIME = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_BYTES = 10 * 1024 * 1024


async def _read_image(upload: UploadFile) -> tuple[bytes, str]:
    if upload.content_type not in ALLOWED_MIME:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported type {upload.content_type}. Use JPEG, PNG, or WebP.",
        )
    data = await upload.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds 10 MB limit.")
    if not data:
        raise HTTPException(status_code=400, detail="Empty file.")
    return data, upload.content_type or "image/jpeg"


@router.get("/health", response_model=HealthResponse)
def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        collection=settings.chroma_collection_name,
        document_count=collection_document_count(settings),
    )


@router.post("/ingest", response_model=IngestResponse)
def ingest(
    body: IngestRequest,
    settings: Settings = Depends(get_settings),
) -> IngestResponse:
    try:
        docs, chunks = ingest_corpus(settings, reset=body.reset_collection)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingest failed: {e}") from e

    return IngestResponse(
        documents_ingested=docs,
        chunks_created=chunks,
        collection_name=settings.chroma_collection_name,
    )


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(
    file: UploadFile = File(..., description="Artwork image to analyze"),
    retrieval: ArtRetrievalService = Depends(get_retrieval_service),
    settings: Settings = Depends(get_settings),
) -> AnalyzeResponse:
    image_bytes, mime = await _read_image(file)

    doc_count = collection_document_count(settings)
    if doc_count == 0:
        raise HTTPException(
            status_code=400,
            detail="Corpus is empty. POST /api/v1/ingest first.",
        )

    try:
        description, query, matches = await retrieval.analyze_and_retrieve(
            image_bytes, mime_type=mime
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Analysis failed: {e}") from e

    return AnalyzeResponse(
        image_description=description,
        query_text=query,
        matches=matches,
    )
