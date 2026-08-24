"""Configuration for infrastructure database adapters."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()

def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


@dataclass(frozen=True, slots=True)
class DatabaseSettings:
    """Connection URLs for the two independent PostgreSQL databases."""

    platform_url: str | URL
    schemas_url: str | URL

    @classmethod
    def from_environment(cls) -> "DatabaseSettings":
        """Read explicit URLs, falling back to the project's legacy variables."""
        platform_url = os.getenv("PLATFORM_DATABASE_URL")
        schemas_url = os.getenv("SCHEMAS_DATABASE_URL")

        if platform_url and schemas_url:
            return cls(platform_url=platform_url, schemas_url=schemas_url)

        password = _required("POSTGRESQL_PASSWORD")
        host = _required("POSTGRESQL_HOST")
        user = os.getenv("POSTGRESQL_USER", "postgres")
        platform_port = int(os.getenv("PLATFORM_POSTGRESQL_PORT", os.getenv("POSTGRESQL_PORT", "5432")))
        schemas_port = int(os.getenv("SCHEMAS_POSTGRESQL_PORT", "5433"))

        return cls(
            platform_url=URL.create(
                "postgresql+psycopg2",
                username=user,
                password=password,
                host=host,
                port=platform_port,
                database=os.getenv("PLATFORM_DATABASE_NAME", os.getenv("DATABASE_NAME", "platform-dynamic")),
            ),
            schemas_url=URL.create(
                "postgresql+psycopg2",
                username=user,
                password=password,
                host=host,
                port=schemas_port,
                database=os.getenv("SCHEMAS_DATABASE_NAME", "schemas-dynamic"),
            ),
        )
