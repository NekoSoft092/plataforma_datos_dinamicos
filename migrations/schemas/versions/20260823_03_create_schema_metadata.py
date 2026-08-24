"""Create metadata tables for runtime schema definitions.

Revision ID: 20260823_03
Revises: 20260823_02
Create Date: 2026-08-23
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20260823_03"
down_revision = "20260823_02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "schema_definitions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=63), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_table(
        "schema_fields",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("schema_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("key", sa.String(length=63), nullable=False),
        sa.Column("value", sa.String(length=255), nullable=False),
        sa.Column("data_type", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(["schema_id"], ["schema_definitions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("schema_id", "key", name="uq_schema_fields_schema_key"),
    )


def downgrade() -> None:
    op.drop_table("schema_fields")
    op.drop_table("schema_definitions")
