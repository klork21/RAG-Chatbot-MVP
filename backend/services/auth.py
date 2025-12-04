from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from backend.schemas import UserClaims
from backend.services.config import Settings, get_settings


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def _user_store(settings: Settings) -> Dict[str, Dict[str, Any]]:
    hashed = pwd_context.hash(settings.admin_password)
    return {
        settings.admin_username: {
            "username": settings.admin_username,
            "full_name": "Administrator",
            "hashed_password": hashed,
            "is_admin": True,
        }
    }


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def authenticate_user(settings: Settings, username: str, password: str) -> Optional[UserClaims]:
    users = _user_store(settings)
    user = users.get(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return UserClaims(username=user["username"], is_admin=user.get("is_admin", False))


def create_access_token(data: dict[str, Any], settings: Settings, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return encoded_jwt


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    settings: Settings = Depends(get_settings),
) -> UserClaims:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_exception
        is_admin = bool(payload.get("is_admin", False))
        return UserClaims(username=username, is_admin=is_admin)
    except JWTError as exc:
        raise credentials_exception from exc


async def require_admin_user(
    current_user: UserClaims = Depends(get_current_user),
) -> UserClaims:
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required")
    return current_user


async def require_jwt_or_api_key(
    token: str | None = Depends(oauth2_scheme_optional),
    api_key: str | None = Header(default=None, convert_underscores=False, alias="x-api-key"),
    settings: Settings = Depends(get_settings),
) -> UserClaims:
    if api_key and api_key in settings.api_keys:
        return UserClaims(username="api-key-user", is_admin=True)
    if token:
        try:
            payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
            username: str | None = payload.get("sub")
            if username is None:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid JWT payload")
            is_admin = bool(payload.get("is_admin", False))
            return UserClaims(username=username, is_admin=is_admin)
        except JWTError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc
    if api_key:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API key")
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")