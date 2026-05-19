# ArtRAG

**Artistic Retrieval-Augmented Generation** — a proof-of-concept backend that analyzes uploaded artwork with a vision LLM and retrieves stylistic matches and historical context from a ChromaDB corpus of art-history text.

## Tech stack

- **FastAPI** — REST API with dependency injection
- **LangChain** — orchestration for vision LLM and embeddings
- **ChromaDB** — vector store for art-history corpus
- **Mistral** — vision + embedding models (configure `MISTRAL_API_KEY` and model names in `.env`)

## Project structure

```
app/
├── main.py              # FastAPI application
├── config.py            # Settings (pydantic-settings)
├── dependencies.py      # DI providers
├── api/routes.py        # /health, /ingest, /analyze
├── db/chroma_setup.py   # Chroma client & vector store
├── services/
│   ├── agent.py         # Vision analysis agent
│   ├── ingest.py        # Corpus ingestion pipeline
│   └── retrieval.py     # Analyze + semantic search
└── models/schemas.py    # Request/response models
data/sample_corpus.json  # Seed art-history corpus
```

## Requirements

- Python 3.10+ recommended (3.9 supported with `from __future__ import annotations`)
- Mistral API key and model access configured via `MISTRAL_API_KEY` and model names

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**API key (required)** — run these as **separate** commands (do not paste the comment text):

```bash
cp .env.example .env
```

Open `.env` in any editor and replace the placeholder on the first line:

```env
MISTRAL_API_KEY=your-mistral-api-key-here
```

Save the file, then start the server.

## Run the server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Initialize the Chroma database

Ingest the sample corpus (use `reset_collection: true` on first run):

```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{"reset_collection": true}'
```

Check health:

```bash
curl http://localhost:8000/api/v1/health
```

## Analyze an artwork

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -F "file=@/path/to/your/artwork.jpg"
```

**Response fields:**

| Field | Description |
|-------|-------------|
| `image_description` | Vision LLM analysis (style, medium, era, keywords) |
| `query_text` | Text used for Chroma similarity search |
| `matches` | Top-k corpus chunks with metadata and distance scores |

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v1/health` | Service health and corpus document count |
| `POST` | `/api/v1/ingest` | Chunk, embed, and store `data/sample_corpus.json` |
| `POST` | `/api/v1/analyze` | Upload image → vision analysis → retrieval |

## Extending the corpus

Add entries to `data/sample_corpus.json`. Each object should include:

- `text` (required) — prose for embedding
- `id`, `type`, `movement`, `artist`, `title` (optional metadata returned in matches)

Then re-run `POST /api/v1/ingest` with `"reset_collection": true`.

## Open-source vision models

To use a local OpenAI-compatible endpoint (e.g. Ollama + LLaVA), set the appropriate base URL in `.env` and point `VisionAnalysisAgent` at that base URL via `ChatOpenAI(base_url=...)`.
