import httpx
from typing import List


class MistralEmbeddings:
    def __init__(self, api_key: str, model: str = "mistral-embed") -> None:
        self.api_key = api_key
        self.model = model
        self.endpoint = "https://api.mistral.ai/v1/embeddings"
        self._headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

    def _request(self, inputs: List[str]) -> List[List[float]]:
        payload = {"model": self.model, "input": inputs}
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(self.endpoint, json=payload, headers=self._headers)
            resp.raise_for_status()
            data = resp.json()
        # Expecting response structure: {"data": [{"embedding": [...]}, ...]}
        return [item["embedding"] for item in data.get("data", [])]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self._request(texts)

    def embed_query(self, text: str) -> List[float]:
        return self._request([text])[0]
