"""Dynamic key-value data owned by a platform user."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserSchema:
    id: int | None
    user_email: str
    key: str
    value: str
