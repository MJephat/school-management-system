
from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "School Management System"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"

    ENVIRONMENT: Literal[
        "development",
        "testing",
        "production",
    ] = "development"

    DATABASE_URL: str
    SECRET_KEY: str

    ALGORITHM: Literal["HS256"] = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        gt=0,
        le=1440,
    )

    CORS_ORIGINS: list[str] = [
        "http://localhost:5173"
    ]

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if len(value.encode("utf-8")) < 32:
            raise ValueError(
                "SECRET_KEY must contain at least 32 bytes"
            )

        insecure_values = {
            "secret",
            "secretkey",
            "changeme",
            "your-secret-key",
        }

        if value.lower() in insecure_values:
            raise ValueError(
                "SECRET_KEY must not use a default or placeholder value"
            )

        return value

    @field_validator("CORS_ORIGINS")
    @classmethod
    def validate_cors_origins(
        cls,
        origins: list[str],
    ) -> list[str]:

        cleaned = [origin.rstrip("/") for origin in origins]

        if "*" in cleaned:
            raise ValueError(
                "Wildcard CORS origins are not allowed"
            )

        return cleaned

    @model_validator(mode="after")
    def validate_production_settings(self):

        if self.ENVIRONMENT == "production":

            if not self.CORS_ORIGINS:
                raise ValueError(
                    "Production requires explicit CORS origins"
                )

            for origin in self.CORS_ORIGINS:
                if not origin.startswith("https://"):
                    raise ValueError(
                        "Production CORS origins must use HTTPS"
                    )

        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
