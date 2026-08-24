"""SQLAlchemy implementation of the database session port."""

from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.engine.url import URL
from sqlalchemy.orm import Session, sessionmaker

from domains.ports.database import SessionProvider

from .settings import DatabaseSettings


class SQLAlchemySessionProvider(SessionProvider):
    """Owns the engine and session factory for exactly one database."""

    def __init__(self, url: str | URL) -> None:
        self._engine = create_engine(url, pool_pre_ping=True)
        self._session_factory = sessionmaker(bind=self._engine, autoflush=False, expire_on_commit=False)

    @contextmanager
    def session_context(self) -> Generator[Session, None, None]:
        """Provide a managed session for infrastructure startup tasks."""
        session = self._session_factory()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def session(self) -> Generator[Session, None, None]:
        """Yield a session for framework dependencies."""
        with self.session_context() as session:
            yield session

    def dispose(self) -> None:
        self._engine.dispose()

    @property
    def engine(self) -> Engine:
        """Used only by infrastructure schema initialization."""
        return self._engine


@dataclass(frozen=True, slots=True)
class DatabaseConnections:
    """Named adapters; never use one database's session for the other context."""

    platform: SQLAlchemySessionProvider
    schemas: SQLAlchemySessionProvider

    @classmethod
    def from_settings(cls, settings: DatabaseSettings) -> "DatabaseConnections":
        return cls(
            platform=SQLAlchemySessionProvider(settings.platform_url),
            schemas=SQLAlchemySessionProvider(settings.schemas_url),
        )

    def dispose(self) -> None:
        self.platform.dispose()
        self.schemas.dispose()
