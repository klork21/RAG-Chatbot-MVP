from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from backend.schemas import TokenResponse
from backend.services.auth import authenticate_user, create_access_token
from backend.dependencies import get_settings_cached

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends()) -> TokenResponse:
    settings = get_settings_cached()
    user = authenticate_user(settings, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": user.username, "is_admin": user.is_admin}, settings)
    return TokenResponse(access_token=token)
