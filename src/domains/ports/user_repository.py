"""Outbound port required by the user-registration use case."""

from typing import Protocol

from domains.entities.user import User


class UserRepository(Protocol):
    def find_by_email(self, email: str) -> User | None: ...

    def create(self, user: User) -> User: ...
