"""FastAPI dependencies that expose database sessions to application adapters."""

from collections.abc import Generator

from fastapi import Request
from sqlalchemy.orm import Session

from .connections import DatabaseConnections


def _connections(request: Request) -> DatabaseConnections:
    return request.app.state.databases


def get_platform_session(request: Request) -> Generator[Session, None, None]:
    """Session for operational/platform data only."""
    yield from _connections(request).platform.session()


def get_schemas_session(request: Request) -> Generator[Session, None, None]:
    """Session for dynamic-schema metadata only."""
    yield from _connections(request).schemas.session()

