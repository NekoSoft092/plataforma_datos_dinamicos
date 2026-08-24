"""PostgreSQL implementation for dynamic schema metadata."""

from uuid import UUID

from sqlalchemy import ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from domains.entities.field import Field
from domains.entities.schema_definition import SchemaDefinition

from .schemas_user_repository import SchemasBase


class SchemaDefinitionRecord(SchemasBase):
    __tablename__ = "schema_definitions"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(63), nullable=False, unique=True)
    fields: Mapped[list["SchemaFieldRecord"]] = relationship(
        back_populates="schema", cascade="all, delete-orphan", lazy="selectin"
    )


class SchemaFieldRecord(SchemasBase):
    __tablename__ = "schema_fields"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    schema_id: Mapped[UUID] = mapped_column(ForeignKey("schema_definitions.id"), nullable=False)
    key: Mapped[str] = mapped_column(String(63), nullable=False)
    value: Mapped[str] = mapped_column(String(255), nullable=False)
    data_type: Mapped[str] = mapped_column(String(20), nullable=False)
    schema: Mapped[SchemaDefinitionRecord] = relationship(back_populates="fields")


class SQLAlchemySchemaDefinitionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def find_by_name(self, name: str) -> SchemaDefinition | None:
        record = self._session.query(SchemaDefinitionRecord).filter_by(name=name).one_or_none()
        return self._to_entity(record) if record else None

    def create(self, schema: SchemaDefinition) -> SchemaDefinition:
        record = SchemaDefinitionRecord(
            id=schema.id,
            name=schema.name,
            fields=[
                SchemaFieldRecord(
                    id=field.id,
                    key=field.key,
                    value=field.value,
                    data_type=field.data_type,
                )
                for field in schema.fields
            ],
        )
        self._session.add(record)
        self._session.commit()
        return schema

    @staticmethod
    def _to_entity(record: SchemaDefinitionRecord) -> SchemaDefinition:
        return SchemaDefinition(
            id=record.id,
            name=record.name,
            fields=tuple(
                Field(id=field.id, key=field.key, value=field.value, data_type=field.data_type)
                for field in record.fields
            ),
        )
