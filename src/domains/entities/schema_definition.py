"""A database-backed dynamic schema definition."""

from dataclasses import dataclass
from uuid import UUID

from .field import Field


@dataclass(frozen=True, slots=True)
class SchemaDefinition:
    id: UUID
    name: str
    fields: tuple[Field, ...]
