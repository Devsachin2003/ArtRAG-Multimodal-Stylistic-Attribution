from __future__ import annotations

import argparse
import json
import uuid
from pathlib import Path
from typing import Any, Iterable, List

from chromadb import PersistentClient

from app.config import Settings, get_settings
from app.db.chroma_setup import get_embeddings

DEFAULT_DATASET = Path(__file__).resolve().parent / "data" / "art_styles_seed.json"
DEFAULT_COLLECTION = "art_styles"


def load_dataset(path: Path) -> List[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("Dataset must be a JSON array of objects")

    records: List[dict[str, Any]] = []
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"Item {index} is not an object")
        text = str(item.get("text", "")).strip()
        metadata = item.get("metadata")

        if not text:
            raise ValueError(f"Item {index} is missing text")
        if not isinstance(metadata, dict):
            raise ValueError(f"Item {index} is missing metadata")

        for required_key in ("title", "artist", "movement", "type"):
            if required_key not in metadata:
                raise ValueError(f"Item {index} metadata missing required key: {required_key}")

        records.append(
            {
                "id": str(item.get("id") or uuid.uuid4()),
                "text": text,
                "metadata": {k: str(v) if v is not None else "" for k, v in metadata.items()},
            }
        )
    return records


def coerce_metadata(metadata: dict[str, Any]) -> dict[str, str]:
    return {k: str(v) for k, v in metadata.items()}


def seed_collection(
    dataset_path: Path,
    collection_name: str,
    reset: bool = False,
) -> tuple[int, str]:
    settings: Settings = get_settings()
    client = PersistentClient(path=str(settings.chroma_persist_dir))
    if reset:
        try:
            client.delete_collection(collection_name)
        except Exception:
            pass

    collection = client.get_or_create_collection(name=collection_name)
    embeddings = get_embeddings(settings)
    records = load_dataset(dataset_path)

    texts = [record["text"] for record in records]
    ids = [record["id"] for record in records]
    metadatas = [coerce_metadata(record["metadata"]) for record in records]
    vectors = embeddings.embed_documents(texts)

    collection.add(
        ids=ids,
        documents=texts,
        metadatas=metadatas,
        embeddings=vectors,
    )
    return len(records), collection_name


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Seed the ArtRAG Chroma collection with art history styles")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET,
        help=f"Path to the JSON dataset (default: {DEFAULT_DATASET})",
    )
    parser.add_argument(
        "--collection",
        type=str,
        default=DEFAULT_COLLECTION,
        help=f"Chroma collection name (default: {DEFAULT_COLLECTION})",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete the target collection before seeding",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    count, collection_name = seed_collection(
        dataset_path=args.dataset,
        collection_name=args.collection,
        reset=args.reset,
    )
    print(f"Seeded {count} documents into collection '{collection_name}'")


if __name__ == "__main__":
    main()
