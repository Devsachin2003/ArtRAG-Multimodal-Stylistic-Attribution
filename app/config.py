from __future__ import annotations

from enum import Enum
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_ENV_FILE = _PROJECT_ROOT / ".env"


class LLMProvider(str, Enum):
    OPENAI = "openai"
    MISTRAL = "mistral"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Set one of these (Mistral matches your current .env)
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    mistral_api_key: Optional[str] = Field(default=None, description="Mistral API key")

    llm_provider: LLMProvider = Field(
        default=LLMProvider.OPENAI,
        description="openai or mistral — auto-detected from API keys if not set",
    )
    vision_model: str = Field(default="gpt-4o", description="Multimodal model for image analysis")
    embedding_model: str = Field(
        default="text-embedding-3-small",
        description="Embedding model for ChromaDB",
    )
    chroma_persist_dir: Path = Field(default=Path("./chroma_data"))
    chroma_collection_name: str = Field(default="art_history")
    retrieval_top_k: int = Field(default=5, ge=1, le=20)
    chunk_size: int = Field(default=800)
    chunk_overlap: int = Field(default=120)
    sample_corpus_path: Path = Field(default=Path("./data/sample_corpus.json"))
    app_title: str = "ArtRAG"
    app_version: str = "0.1.0"

    @field_validator("vision_model", "embedding_model", mode="before")
    @classmethod
    def strip_env_comments(cls, value: object) -> object:
        if isinstance(value, str):
            return value.split("#", 1)[0].strip()
        return value

    @model_validator(mode="after")
    def resolve_provider_and_keys(self) -> Settings:
        openai_key = (self.openai_api_key or "").strip()
        mistral_key = (self.mistral_api_key or "").strip()
        placeholder = "sk-your-key-here"

        if openai_key == placeholder:
            openai_key = ""
        if mistral_key == placeholder:
            mistral_key = ""

        has_openai = bool(openai_key)
        has_mistral = bool(mistral_key)

        if not has_openai and not has_mistral:
            raise ValueError(
                f"Set MISTRAL_API_KEY or OPENAI_API_KEY in {_ENV_FILE}. "
                "You currently use Mistral — add: MISTRAL_API_KEY=your-key"
            )

        if has_mistral and not has_openai:
            self.llm_provider = LLMProvider.MISTRAL
            self.mistral_api_key = mistral_key
            self.openai_api_key = None
        elif has_openai and not has_mistral:
            self.llm_provider = LLMProvider.OPENAI
            self.openai_api_key = openai_key
            self.mistral_api_key = None
        elif has_mistral:
            # Prefer explicit mistral when both are set and models look Mistral-native
            if self.embedding_model.startswith("mistral") or "pixtral" in self.vision_model.lower():
                self.llm_provider = LLMProvider.MISTRAL
                self.mistral_api_key = mistral_key
            else:
                self.llm_provider = LLMProvider.OPENAI
                self.openai_api_key = openai_key
        return self

    @property
    def active_api_key(self) -> str:
        if self.llm_provider == LLMProvider.MISTRAL:
            assert self.mistral_api_key
            return self.mistral_api_key
        assert self.openai_api_key
        return self.openai_api_key


@lru_cache
def get_settings() -> Settings:
    return Settings()
