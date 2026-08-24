"""HTTP adapter for user registration."""

import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from application.users.create_user import CreateUser, CreateUserCommand, UserEmailAlreadyRegistered
from infrastructure.database.dependencies import get_platform_session
from infrastructure.persistence.platform_user_repository import SQLAlchemyUserRepository
from infrastructure.security.bcrypt_hasher import BcryptPasswordHasher


router = APIRouter(prefix="/users", tags=["users"])
_PHONE_WITH_COUNTRY_CODE = re.compile(r"^\+[1-9]\d{6,14}$")


class CreateUserRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=8, max_length=72)
    phone_number: str = Field(description="E.164 phone number including country code, for example +573001234567")

    @field_validator("email")
    @classmethod
    def email_must_be_valid(cls, value: str) -> str:
        candidate = value.strip()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", candidate):
            raise ValueError("Must be a valid email address")
        return candidate

    @field_validator("phone_number")
    @classmethod
    def phone_must_include_country_code(cls, value: str) -> str:
        if not _PHONE_WITH_COUNTRY_CODE.fullmatch(value):
            raise ValueError("Must use E.164 format with country code, for example +573001234567")
        return value


class UserResponse(BaseModel):
    name: str
    email: str
    phone_number: str


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: CreateUserRequest,
    session: Annotated[Session, Depends(get_platform_session)],
) -> UserResponse:
    use_case = CreateUser(SQLAlchemyUserRepository(session), BcryptPasswordHasher())
    try:
        user = use_case.execute(
            CreateUserCommand(
                name=payload.name,
                email=payload.email,
                password=payload.password,
                phone_number=payload.phone_number,
            )
        )
    except UserEmailAlreadyRegistered as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email address is already registered") from error

    return UserResponse(name=user.name, email=user.email, phone_number=user.phone_number)
