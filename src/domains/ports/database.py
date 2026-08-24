"""Database abstractions used outside infrastructure.

The application receives these factories through dependency injection instead of
creating SQLAlchemy engines itself.
"""

from collections.abc import Generator
from typing import Any, Protocol


class SessionProvider(Protocol):
    """Provides a transactional SQL session for one bounded database."""

    def session(self) -> Generator[Any, None, None]:
        """Yield a session and close it when the unit of work ends."""
