from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserClaims(BaseModel):
    username: str
    is_admin: bool = False


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    chunks_indexed: int


class EmbeddingRequest(BaseModel):
    texts: List[str]


class EmbeddingResponse(BaseModel):
    embeddings: List[List[float]]


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(5, ge=1, le=20)


class SearchChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    text: str
    score: float


class SearchResponse(BaseModel):
    results: List[SearchChunk]


class ChatHistoryTurn(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    query: str
    history: List[ChatHistoryTurn] = []


class ChatResponse(BaseModel):
    answer: str
    sources: List[SearchChunk]


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    path: str
    created_at: datetime


class DocumentListResponse(BaseModel):
    documents: List[DocumentMetadata]


class ReindexResponse(BaseModel):
    documents_indexed: int


class MessageResponse(BaseModel):
    message: str
    details: Optional[Any] = None
