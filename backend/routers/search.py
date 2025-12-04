from fastapi import APIRouter, Depends

from backend.dependencies import get_rag_pipeline
from backend.schemas import SearchRequest, SearchResponse, UserClaims
from backend.services.auth import get_current_user
from backend.services.rag_pipeline import RagPipeline

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=SearchResponse)
async def semantic_search(
    payload: SearchRequest,
    _: UserClaims = Depends(get_current_user),
    pipeline: RagPipeline = Depends(get_rag_pipeline),
) -> SearchResponse:
    results = pipeline.retrieve(payload.query, payload.top_k)
    return SearchResponse(results=results)
