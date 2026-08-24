"""HTTP adapter that creates database-backed dynamic schemas."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field as PydanticField
from sqlalchemy.orm import Session

from application.schemas.create_schema_definition import (
    CreateSchemaDefinition,
    CreateSchemaDefinitionCommand,
    FieldInput,
    InvalidSchemaField,
    SchemaNameAlreadyExists,
)
from infrastructure.database.dependencies import get_schemas_session
from infrastructure.database.migrations import create_schema_table_migration
from infrastructure.database.settings import DatabaseSettings
from infrastructure.persistence.schema_definition_repository import SQLAlchemySchemaDefinitionRepository


router = APIRouter(prefix="/schemas", tags=["schema-definitions"])


class CreateFieldRequest(BaseModel):
    key: str = PydanticField(min_length=1, max_length=63, pattern=r"^[A-Za-z][A-Za-z0-9_]*$")
    value: str = PydanticField(min_length=1, max_length=255)
    data_type: str = PydanticField(pattern=r"^(string|text|integer|decimal|boolean|date|datetime|uuid)$")


class CreateSchemaRequest(BaseModel):
    name: str = PydanticField(min_length=1, max_length=63, pattern=r"^[A-Za-z][A-Za-z0-9_]*$")
    fields: list[CreateFieldRequest] = PydanticField(min_length=1)


class FieldResponse(BaseModel):
    id: UUID
    key: str
    value: str
    data_type: str


class SchemaResponse(BaseModel):
    id: UUID
    name: str
    fields: list[FieldResponse]


@router.post("", response_model=SchemaResponse, status_code=status.HTTP_200_OK)
def create_schema(
    payload: CreateSchemaRequest,
    session: Annotated[Session, Depends(get_schemas_session)],
) -> SchemaResponse:
    use_case = CreateSchemaDefinition(SQLAlchemySchemaDefinitionRepository(session))
    try:
        schema = use_case.execute(
            CreateSchemaDefinitionCommand(
                name=payload.name,
                fields=tuple(
                    FieldInput(key=field.key, value=field.value, data_type=field.data_type)
                    for field in payload.fields
                ),
            )
        )
    except SchemaNameAlreadyExists as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Schema name already exists") from error
    except InvalidSchemaField as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid schema field") from error

    create_schema_table_migration(DatabaseSettings.from_environment().schemas_url, schema.id, schema.name, schema.fields)
    SQLAlchemySchemaDefinitionRepository(session).create(schema)
    return SchemaResponse(
        id=schema.id,
        name=schema.name,
        fields=[FieldResponse(id=field.id, key=field.key, value=field.value, data_type=field.data_type) for field in schema.fields],
    )
