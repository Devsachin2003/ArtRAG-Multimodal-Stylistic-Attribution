import httpx
import asyncio
from typing import Any, List


class MistralChat:
    def __init__(self, api_key: str, model: str = "pixtral-large-latest", temperature: float = 0.2, max_tokens: int = 1024) -> None:
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.endpoint = "https://api.mistral.ai/generate"
        self._headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

    async def ainvoke(self, messages: List[Any]) -> Any:
        # Build a simple text prompt from SystemMessage and HumanMessage text parts.
        parts: List[str] = []
        for msg in messages:
            content = getattr(msg, "content", None)
            if isinstance(content, str):
                parts.append(content)
            elif isinstance(content, list):
                # content may be a list of dicts with {type: 'text'|'image_url', text|image_url}
                for item in content:
                    try:
                        if item.get("type") == "text":
                            parts.append(item.get("text", ""))
                    except Exception:
                        continue
        prompt = "\n\n".join([p for p in parts if p])
        payload = {
            "model": self.model,
            "input": prompt,
            "temperature": float(self.temperature),
            "max_tokens": int(self.max_tokens),
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(self.endpoint, json=payload, headers=self._headers)
            resp.raise_for_status()
            data = resp.json()
        # Try to extract common fields from potential response shapes
        # Mistral responses may include 'results' or 'output' or 'choices'. Fallback to full json string.
        text = None
        if isinstance(data, dict):
            if "results" in data and isinstance(data["results"], list):
                first = data["results"][0]
                if isinstance(first, dict) and "content" in first and isinstance(first["content"], list):
                    for c in first["content"]:
                        if c.get("type") in ("output_text", "text") and c.get("text"):
                            text = c.get("text")
                            break
                if not text and "text" in first:
                    text = first.get("text")
            if not text and "output" in data:
                text = data["output"]
            if not text and "choices" in data and isinstance(data["choices"], list):
                ch = data["choices"][0]
                if isinstance(ch, dict) and "message" in ch and isinstance(ch["message"], dict):
                    text = ch["message"].get("content")
        if text is None:
            # fallback: return the whole payload as string
            return type("Resp", (), {"content": str(data)})
        return type("Resp", (), {"content": text})
