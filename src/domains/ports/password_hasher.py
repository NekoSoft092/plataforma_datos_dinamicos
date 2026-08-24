"""Outbound port for password hashing."""

from typing import Protocol


class PasswordHasher(Protocol):
    def hash(self, plain_password: str) -> str: ...

