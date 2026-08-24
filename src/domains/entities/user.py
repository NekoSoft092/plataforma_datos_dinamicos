"""User entity for the platform bounded context."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class User:
    name: str
    email: str
    password_hash: str
    phone_number: str
