import os
from typing import Any, List, Optional, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings
    ====================
    All values are dynamically loaded from the .env file.
    No credentials or secrets should be hardcoded in this file.
    """
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    PORT: int = 8005
    HOST: str = "0.0.0.0"

    # Database & Supabase (loaded automatically from .env)
    DATABASE_URL: str = Field(..., description="PostgreSQL connection string")
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None

    # JWT Authentication (loaded automatically from .env)
    JWT_SECRET: str = Field(..., description="Secret key for signing JWTs")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # CORS
    CORS_ORIGINS: Union[List[str], str] = ["*"]

    @field_validator("DEBUG", mode="before")
    @classmethod
    def assemble_debug(cls, v: Any) -> bool:
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            val = v.strip().lower()
            if val in ("true", "1", "yes", "t", "dev", "development"):
                return True
            if val in ("false", "0", "no", "f", "release", "prod", "production"):
                return False
        return True

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, (list, tuple)):
            return list(v)
        return ["*"]

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
