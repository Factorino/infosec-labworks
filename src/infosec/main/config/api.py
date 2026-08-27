from enum import StrEnum

from pydantic import Field

from infosec.main.config.base import BaseConfig


class Environment(StrEnum):
    DEV = "development"
    PROD = "production"
    TEST = "testing"


class CORSConfig(BaseConfig):
    allow_origins: list[str] = Field(default_factory=lambda: ["*"])
    allow_credentials: bool = False
    allow_methods: list[str] = Field(default_factory=lambda: ["*"])
    allow_headers: list[str] = Field(default_factory=lambda: ["*"])
    max_age: int = 600


class APIConfig(BaseConfig):
    host: str = Field(default="0.0.0.0", validation_alias="INFOSEC_API_HOST")  # noqa: S104
    port: int = Field(default=8000, validation_alias="INFOSEC_API_PORT")
    workers: int = 1
    debug: bool = Field(default=False, validation_alias="INFOSEC_API_DEBUG")
    environment: Environment = Field(
        default=Environment.DEV,
        validation_alias="INFOSEC_ENVIRONMENT",
    )
    cors: CORSConfig = Field(default_factory=CORSConfig)
