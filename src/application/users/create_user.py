"""Use case for registering a platform user."""

from dataclasses import dataclass

from domains.entities.user import User
from domains.ports.password_hasher import PasswordHasher
from domains.ports.user_repository import UserRepository


class UserEmailAlreadyRegistered(Exception):
    """Raised when an email already belongs to a platform user."""


@dataclass(frozen=True, slots=True)
class CreateUserCommand:
    name: str
    email: str
    password: str
    phone_number: str


class CreateUser:
    def __init__(self, users: UserRepository, password_hasher: PasswordHasher) -> None:
        self._users = users
        self._password_hasher = password_hasher

    def execute(self, command: CreateUserCommand) -> User:
        email = command.email.strip().lower()
        if self._users.find_by_email(email):
            raise UserEmailAlreadyRegistered

        return self._users.create(
            User(
                name=command.name.strip(),
                email=email,
                password_hash=self._password_hasher.hash(command.password),
                phone_number=command.phone_number,
            )
        )
