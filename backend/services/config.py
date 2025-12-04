from functools import lru_cache
from typing import List, Optional

from pydantic import BaseSettings, Field, validator


class Settings(BaseSettings):
    """Central application configuration."""

    environment: str = Field("local", description="Deployment environment name")
    openai_api_key: str = Field("test-openai-key", env="OPENAI_API_KEY")
    openai_chat_model: str = Field("gpt-4o", env="OPENAI_CHAT_MODEL")
    openai_embedding_model: str = Field("text-embedding-3-large", env="OPENAI_EMBEDDING_MODEL")
    use_azure_openai: bool = Field(False, env="USE_AZURE_OPENAI")
    azure_openai_endpoint: Optional[str] = Field(None, env="AZURE_OPENAI_ENDPOINT")
    azure_openai_api_key: Optional[str] = Field(None, env="AZURE_OPENAI_API_KEY")
    azure_openai_deployment: Optional[str] = Field(None, env="AZURE_OPENAI_DEPLOYMENT")
    azure_openai_api_version: str = Field("2024-05-01-preview", env="AZURE_OPENAI_API_VERSION")

    qdrant_url: str = Field("http://localhost:6333", env="QDRANT_URL")
    qdrant_api_key: Optional[str] = Field(None, env="QDRANT_API_KEY")
    qdrant_collection_name: str = Field("rag_documents", env="QDRANT_COLLECTION")
    embedding_dimension: int = Field(3072, env="EMBEDDING_DIMENSION")

    storage_path: str = Field("./storage/uploads", env="STORAGE_PATH")
    document_manifest_path: str = Field("./storage/documents.json", env="DOCUMENT_MANIFEST_PATH")

    jwt_secret: str = Field("change-me", env="JWT_SECRET")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(60, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    admin_username: str = Field("admin", env="ADMIN_USERNAME")
    admin_password: str = Field("changeme", env="ADMIN_PASSWORD")

    chunk_size: int = Field(800, env="CHUNK_SIZE")
    chunk_overlap: float = Field(0.2, env="CHUNK_OVERLAP")
    retrieval_top_k: int = Field(5, env="RETRIEVAL_TOP_K")

    api_keys: List[str] = Field(default_factory=list, env="API_KEYS")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

        @classmethod
        def parse_env_var(cls, field_name: str, raw_value: str):
            if field_name == "api_keys":
                if not raw_value:
                    return []
                if isinstance(raw_value, str):
                    return [item.strip() for item in raw_value.split(",") if item.strip()]
            return BaseSettings.Config.parse_env_var(field_name, raw_value)

    @validator("api_keys", pre=True)
    def _split_api_keys(cls, value: Optional[str]) -> List[str]:  # noqa: D401
        if value is None:
            return []
        if isinstance(value, list):
            return value
        return [item.strip() for item in value.split(",") if item.strip()]


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
