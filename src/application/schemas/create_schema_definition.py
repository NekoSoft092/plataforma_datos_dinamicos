"""Use case for defining a new database-backed dynamic schema."""

from dataclasses import dataclass
from uuid import uuid4

from domains.entities.field import Field, SUPPORTED_DATA_TYPES
from domains.entities.schema_definition import SchemaDefinition
from domains.ports.schema_definition_repository import SchemaDefinitionRepository


class SchemaNameAlreadyExists(Exception):
    """Raised when a database table has already been defined with this name."""


class InvalidSchemaField(Exception):
    """Raised when a field's type or key is not allowed."""


@dataclass(frozen=True, slots=True)
class FieldInput:
    key: str
    value: str
    data_type: str


@dataclass(frozen=True, slots=True)
class CreateSchemaDefinitionCommand:
    name: str
    fields: tuple[FieldInput, ...]


class CreateSchemaDefinition:
    def __init__(self, schemas: SchemaDefinitionRepository) -> None:
        self._schemas = schemas

    def execute(self, command: CreateSchemaDefinitionCommand) -> SchemaDefinition:
        name = command.name.strip().lower()
        if self._schemas.find_by_name(name):
            raise SchemaNameAlreadyExists

        keys: set[str] = set()
        fields: list[Field] = []
        for field_input in command.fields:
            key = field_input.key.strip().lower()
            data_type = field_input.data_type.strip().lower()
            if key in keys or data_type not in SUPPORTED_DATA_TYPES:
                raise InvalidSchemaField
            keys.add(key)
            fields.append(Field(id=uuid4(), key=key, value=field_input.value.strip(), data_type=data_type))

        return SchemaDefinition(id=uuid4(), name=name, fields=tuple(fields))
