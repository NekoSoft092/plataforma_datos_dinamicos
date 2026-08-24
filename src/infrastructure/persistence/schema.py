"""Schema initialization owned by the persistence adapter."""

from sqlalchemy import Engine

from .platform_user_repository import PlatformBase


def create_platform_tables(engine: Engine) -> None:
    """Create the tables required by current platform adapters.

    This is intentionally infrastructure-only; production deployments may
    replace it with Alembic migrations without changing the use case.
    """
    PlatformBase.metadata.create_all(bind=engine)
