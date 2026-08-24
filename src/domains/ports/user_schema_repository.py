"""Outbound port for user dynamic-data persistence."""

from typing import Protocol

from domains.entities.user_schema import UserSchema


class UserSchemaRepository(Protocol):
    def create(self, user_schema: UserSchema) -> UserSchema: ...
