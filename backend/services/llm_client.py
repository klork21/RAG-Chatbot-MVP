from __future__ import annotations

from typing import List

from openai import AzureOpenAI, OpenAI

from backend.schemas import ChatHistoryTurn, SearchChunk
from backend.services.config import Settings


class LLMClient:
    """Handles chat completions against GPT models."""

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
            self.model = settings.azure_openai_deployment or settings.openai_chat_model
        else:
            self.client = OpenAI(api_key=settings.openai_api_key)
            self.model = settings.openai_chat_model

    def _build_context(self, chunks: List[SearchChunk]) -> str:
        formatted = []
        for chunk in chunks:
            formatted.append(f"Source: {chunk.filename}\nContent: {chunk.text}")
        return "\n\n".join(formatted)

    def chat(self, question: str, chunks: List[SearchChunk], history: List[ChatHistoryTurn]) -> str:
        system_prompt = (
            "You are a helpful assistant that answers questions strictly based on the provided context. "
            "If the answer is not present in the context, say you don't know. Always cite sources when possible."
        )
        context_block = self._build_context(chunks)
        messages = [{"role": "system", "content": system_prompt}]
        for turn in history:
            messages.append({"role": turn.role, "content": turn.content})
        user_content = f"Context:\n{context_block}\n\nQuestion: {question}" if context_block else question
        messages.append({"role": "user", "content": user_content})
        response = self.client.chat.completions.create(model=self.model, messages=messages)
        return response.choices[0].message.content or ""
