from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from backend.dependencies import get_rag_pipeline
from backend.schemas import UploadResponse, UserClaims
from backend.services.auth import require_jwt_or_api_key
from backend.services.rag_pipeline import RagPipeline

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    user: UserClaims = Depends(require_jwt_or_api_key),
    pipeline: RagPipeline = Depends(get_rag_pipeline),
) -> UploadResponse:
    try:
        document, chunk_count = await pipeline.ingest_upload(
            file,
            metadata={"uploaded_by": user.username},
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return UploadResponse(
        document_id=document.document_id,
        filename=document.filename,
        chunks_indexed=chunk_count,
    )
