from fastapi import APIRouter, Depends

from backend.dependencies import get_llm_client, get_rag_pipeline
from backend.schemas import ChatRequest, ChatResponse, UserClaims
from backend.services.auth import get_current_user
from backend.services.llm_client import LLMClient
from backend.services.rag_pipeline import RagPipeline

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat_with_bot(
    payload: ChatRequest,
    _: UserClaims = Depends(get_current_user),
    pipeline: RagPipeline = Depends(get_rag_pipeline),
    llm_client: LLMClient = Depends(get_llm_client),
) -> ChatResponse:
    chunks = pipeline.retrieve(payload.query)
    answer = llm_client.chat(payload.query, chunks, payload.history)
    return ChatResponse(answer=answer, sources=chunks)
