"""HTTP adapter for user dynamic key-value data."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from application.users.create_user_schema import (
    CreateUserSchema,
    CreateUserSchemaCommand,
    UserNotFound,
    UserSchemaKeyAlreadyExists,
)
from infrastructure.database.dependencies import get_platform_session, get_schemas_session
from infrastructure.persistence.platform_user_repository import SQLAlchemyUserRepository
from infrastructure.persistence.schemas_user_repository import SQLAlchemyUserSchemaRepository


router = APIRouter(prefix="/users", tags=["schemas"])


class CreateUserSchemaRequest(BaseModel):
    key: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z][A-Za-z0-9_-]*$")
    value: str = Field(min_length=1, max_length=1000)


class UserSchemaResponse(BaseModel):
    id: int
    user_email: str
    key: str
    value: str


@router.post("/{user_email}/schemas", response_model=UserSchemaResponse, status_code=status.HTTP_200_OK)
def create_user_schema(
    user_email: str,
    payload: CreateUserSchemaRequest,
    platform_session: Annotated[Session, Depends(get_platform_session)],
    schemas_session: Annotated[Session, Depends(get_schemas_session)],
) -> UserSchemaResponse:
    use_case = CreateUserSchema(
        users=SQLAlchemyUserRepository(platform_session),
        schemas=SQLAlchemyUserSchemaRepository(schemas_session),
    )
    try:
        user_schema = use_case.execute(
            CreateUserSchemaCommand(user_email=user_email, key=payload.key, value=payload.value)
        )
    except UserNotFound as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found") from error
    except UserSchemaKeyAlreadyExists as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A value for this key already exists for the user",
        ) from error

    return UserSchemaResponse(
        id=user_schema.id,
        user_email=user_schema.user_email,
        key=user_schema.key,
        value=user_schema.value,
    )
