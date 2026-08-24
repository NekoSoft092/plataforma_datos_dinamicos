"""Idempotent loader for the local platform-user data dump."""

import json
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from application.users.create_user import CreateUser, CreateUserCommand, UserEmailAlreadyRegistered
from infrastructure.persistence.platform_user_repository import SQLAlchemyUserRepository
from infrastructure.security.bcrypt_hasher import BcryptPasswordHasher


DEFAULT_USERS_DUMP = Path(__file__).resolve().parents[3] / "dump_data" / "users.json"


def seed_platform_users(session: Session, dump_path: Path = DEFAULT_USERS_DUMP) -> None:
    """Load users from the JSON dump and silently skip existing email addresses."""
    records = json.loads(dump_path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("The users dump must contain a JSON array")

    create_user = CreateUser(SQLAlchemyUserRepository(session), BcryptPasswordHasher())
    for record in records:
        _create_if_missing(create_user, record)


def _create_if_missing(create_user: CreateUser, record: Any) -> None:
    if not isinstance(record, dict):
        raise ValueError("Each users dump record must be a JSON object")

    try:
        create_user.execute(
            CreateUserCommand(
                name=str(record["name"]),
                email=str(record["email"]),
                password=str(record["password"]),
                phone_number=str(record["phone_number"]),
            )
        )
    except UserEmailAlreadyRegistered:
        # Existing seed records are intentionally ignored.
        pass
