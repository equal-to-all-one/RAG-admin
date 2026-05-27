import hashlib
import random
from typing import Iterable, List

import requests
from django.conf import settings


class EmbeddingError(Exception):
    pass


class EmbeddingDimensionError(EmbeddingError):
    pass


class EmbeddingStorageDimensionError(EmbeddingDimensionError):
    pass


class BaseEmbeddingProvider:
    def embed_texts(self, texts: Iterable[str]) -> List[List[float]]:
        raise NotImplementedError


class FakeEmbeddingProvider(BaseEmbeddingProvider):
    def __init__(self, dimension: int):
        self.dimension = dimension

    def embed_texts(self, texts: Iterable[str]) -> List[List[float]]:
        vectors = []
        for text in texts:
            seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)
            rng = random.Random(seed)
            vectors.append([round(rng.uniform(-1, 1), 6) for _ in range(self.dimension)])
        return vectors


class OpenAICompatibleEmbeddingProvider(BaseEmbeddingProvider):
    def __init__(self, api_base_url: str, api_key: str, model: str, timeout: int, dimension: int):
        self.api_base_url = api_base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.dimension = dimension

    def embed_texts(self, texts: Iterable[str]) -> List[List[float]]:
        if not self.api_base_url or not self.api_key:
            raise EmbeddingError("Embedding API base URL and API key are required.")

        response = requests.post(
            f"{self.api_base_url}/embeddings",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "input": list(texts),
                "dimensions": self.dimension,
                "encoding_format": "float",
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        data = sorted(payload.get("data", []), key=lambda item: item.get("index", 0))
        return [item["embedding"] for item in data]


def get_embedding_provider() -> BaseEmbeddingProvider:
    provider = settings.EMBEDDING_PROVIDER.lower()
    if provider == "fake":
        return FakeEmbeddingProvider(settings.EMBEDDING_DIMENSION)
    if provider in {"dashscope", "aliyun", "bailian"}:
        return OpenAICompatibleEmbeddingProvider(
            api_base_url=settings.EMBEDDING_DASHSCOPE_BASE_URL,
            api_key=settings.EMBEDDING_DASHSCOPE_API_KEY,
            model=settings.EMBEDDING_MODEL,
            timeout=settings.EMBEDDING_TIMEOUT,
            dimension=settings.EMBEDDING_DIMENSION,
        )
    if provider in {"openai_compatible", "openai-compatible", "openai"}:
        return OpenAICompatibleEmbeddingProvider(
            api_base_url=settings.EMBEDDING_API_BASE_URL,
            api_key=settings.EMBEDDING_API_KEY,
            model=settings.EMBEDDING_MODEL,
            timeout=settings.EMBEDDING_TIMEOUT,
            dimension=settings.EMBEDDING_DIMENSION,
        )
    raise EmbeddingError(f"Unsupported embedding provider: {settings.EMBEDDING_PROVIDER}")


def validate_embedding_dimensions(vectors: List[List[float]], expected_dimension: int) -> None:
    for index, vector in enumerate(vectors):
        if len(vector) != expected_dimension:
            raise EmbeddingDimensionError(
                f"Embedding vector at index {index} has dimension {len(vector)}, expected {expected_dimension}."
            )


def validate_storage_dimension(expected_dimension: int, storage_dimension: int) -> None:
    if expected_dimension != storage_dimension:
        raise EmbeddingStorageDimensionError(
            f"Embedding dimension {expected_dimension} does not match pgvector storage dimension {storage_dimension}. "
            "Change EMBEDDING_VECTOR_STORAGE_DIMENSION only with a matching database migration."
        )
