"""Use case for adding dynamic key-value data to an existing user."""

from dataclasses import dataclass

from domains.entities.user_schema import UserSchema
from domains.ports.user_repository import UserRepository
from domains.ports.user_schema_repository import UserSchemaRepository


class UserNotFound(Exception):
    """Raised when the user does not exist in the platform database."""


class UserSchemaKeyAlreadyExists(Exception):
    """Raised when a user already has data for the requested key."""


@dataclass(frozen=True, slots=True)
class CreateUserSchemaCommand:
    user_email: str
    key: str
    value: str


class CreateUserSchema:
    def __init__(self, users: UserRepository, schemas: UserSchemaRepository) -> None:
        self._users = users
        self._schemas = schemas

    def execute(self, command: CreateUserSchemaCommand) -> UserSchema:
        user_email = command.user_email.strip().lower()
        if self._users.find_by_email(user_email) is None:
            raise UserNotFound

        return self._schemas.create(
            UserSchema(
                id=None,
                user_email=user_email,
                key=command.key.strip(),
                value=command.value.strip(),
            )
        )
