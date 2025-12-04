from fastapi import APIRouter, Depends, HTTPException, status

from backend.dependencies import get_document_store, get_rag_pipeline
from backend.schemas import DocumentListResponse, ReindexResponse, UserClaims
from backend.services.auth import require_jwt_or_api_key
from backend.services.document_store import DocumentStore
from backend.services.rag_pipeline import RagPipeline

router = APIRouter(prefix="/admin", tags=["admin"])


def _ensure_admin(user: UserClaims) -> None:
    if not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required")


@router.post("/reindex", response_model=ReindexResponse)
async def admin_reindex(
    user: UserClaims = Depends(require_jwt_or_api_key),
    pipeline: RagPipeline = Depends(get_rag_pipeline),
) -> ReindexResponse:
    _ensure_admin(user)
    count = await pipeline.reindex_all()
    return ReindexResponse(documents_indexed=count)


@router.get("/list_documents", response_model=DocumentListResponse)
async def admin_list_documents(
    user: UserClaims = Depends(require_jwt_or_api_key),
    store: DocumentStore = Depends(get_document_store),
) -> DocumentListResponse:
    _ensure_admin(user)
    return DocumentListResponse(documents=store.list_documents())
