from __future__ import annotations

import base64
from typing import Final

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_mistralai import ChatMistralAI
from langchain_openai import ChatOpenAI

from app.config import LLMProvider, Settings

VISION_SYSTEM_PROMPT: Final[str] = """You are an expert art historian and visual analyst specializing in
computational art history, style attribution, and material technique identification.

Given an artwork image, produce a structured analysis for retrieval against an art-history knowledge base.

Include:
1. **Medium & technique** (e.g., graphite hatching, impasto oil, watercolor wash, digital brush).
2. **Composition & color** (palette, value structure, focal hierarchy, symmetry/asymmetry).
3. **Stylistic markers** (line quality, brushwork, chiaroscuro, perspective, abstraction level).
4. **Probable era/movement** (with uncertainty; cite visual evidence, not guesswork alone).
5. **Comparable artists/movements** (2–4 hypotheses, ranked by plausibility).
6. **Keywords** — end with a comma-separated line: KEYWORDS: term1, term2, ...

Write 250–400 words. Be precise and scholarly; avoid generic praise."""

VISION_USER_PROMPT: Final[str] = (
    "Analyze this artwork for stylistic retrieval. "
    "Emphasize hatching, brushwork, color composition, and historical period signals."
)


def _build_vision_llm(settings: Settings) -> BaseChatModel:
    if settings.llm_provider == LLMProvider.MISTRAL:
        return ChatMistralAI(
            model=settings.vision_model,
            api_key=settings.mistral_api_key,
            temperature=0.2,
            max_tokens=1024,
        )
    return ChatOpenAI(
        model=settings.vision_model,
        api_key=settings.openai_api_key,
        temperature=0.2,
        max_tokens=1024,
    )


class VisionAnalysisAgent:
    def __init__(self, settings: Settings) -> None:
        self._llm = _build_vision_llm(settings)

    async def analyze_image(self, image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        data_url = f"data:{mime_type};base64,{b64}"

        messages = [
            SystemMessage(content=VISION_SYSTEM_PROMPT),
            HumanMessage(
                content=[
                    {"type": "text", "text": VISION_USER_PROMPT},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ]
            ),
        ]
        response = await self._llm.ainvoke(messages)
        content = response.content
        if isinstance(content, str):
            return content.strip()
        return str(content).strip()

    @staticmethod
    def build_retrieval_query(vision_description: str) -> str:
        """Prefer KEYWORDS line when present; otherwise use full description."""
        for line in vision_description.splitlines():
            if line.strip().upper().startswith("KEYWORDS:"):
                keywords = line.split(":", 1)[1].strip()
                return f"{keywords}\n\n{vision_description[:1200]}"
        return vision_description
