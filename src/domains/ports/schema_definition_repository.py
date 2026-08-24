"""Outbound port for dynamic schema metadata."""

from typing import Protocol

from domains.entities.schema_definition import SchemaDefinition


class SchemaDefinitionRepository(Protocol):
    def find_by_name(self, name: str) -> SchemaDefinition | None: ...

    def create(self, schema: SchemaDefinition) -> SchemaDefinition: ...
