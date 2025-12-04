from __future__ import annotations

from typing import List

from openai import AzureOpenAI, OpenAI

from backend.services.config import Settings


class EmbeddingService:
    """Produces vector embeddings from text chunks."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        if settings.use_azure_openai:
            if not settings.azure_openai_endpoint or not settings.azure_openai_api_key:
                raise ValueError("Azure OpenAI configuration incomplete")
            self.client = AzureOpenAI(
                api_key=settings.azure_openai_api_key,
                api_version=settings.azure_openai_api_version,
                azure_endpoint=settings.azure_openai_endpoint,
            )
            self.model = settings.azure_openai_deployment or settings.openai_embedding_model
        else:
            self.client = OpenAI(api_key=settings.openai_api_key)
            self.model = settings.openai_embedding_model

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        response = self.client.embeddings.create(model=self.model, input=texts)
        return [item.embedding for item in response.data]
