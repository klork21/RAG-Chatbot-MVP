from fastapi import APIRouter, Depends

from backend.dependencies import get_embedding_service
from backend.schemas import EmbeddingRequest, EmbeddingResponse, UserClaims
from backend.services.auth import get_current_user
from backend.services.embeddings import EmbeddingService

router = APIRouter(prefix="/embed", tags=["embeddings"])


@router.post("", response_model=EmbeddingResponse)
async def embed_text(
    payload: EmbeddingRequest,
    _: UserClaims = Depends(get_current_user),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
) -> EmbeddingResponse:
    vectors = embedding_service.embed_texts(payload.texts)
    return EmbeddingResponse(embeddings=vectors)
