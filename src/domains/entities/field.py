"""A typed field belonging to a dynamic schema definition."""

from dataclasses import dataclass
from uuid import UUID


SUPPORTED_DATA_TYPES = frozenset({"string", "text", "integer", "decimal", "boolean", "date", "datetime", "uuid"})


@dataclass(frozen=True, slots=True)
class Field:
    id: UUID
    key: str
    value: str
    data_type: str
