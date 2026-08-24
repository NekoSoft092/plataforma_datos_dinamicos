"""Use user email instead of user id in schemas_db.

Revision ID: 20260823_02
Revises: 20260823_01
Create Date: 2026-08-23
"""

from alembic import op
import sqlalchemy as sa


revision = "20260823_02"
down_revision = "20260823_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Migrate existing installations that used the legacy user_id column."""
    inspector = sa.inspect(op.get_bind())
    columns = {column["name"] for column in inspector.get_columns("user_schemas")}
    if "user_email" in columns:
        return

    op.add_column("user_schemas", sa.Column("user_email", sa.String(length=320), nullable=True))
    op.alter_column("user_schemas", "user_id", existing_type=sa.Integer(), nullable=True)
    op.drop_constraint("uq_user_schemas_user_key", "user_schemas", type_="unique")
    op.drop_index("ix_user_schemas_user_id", table_name="user_schemas")
    op.create_unique_constraint("uq_user_schemas_email_key", "user_schemas", ["user_email", "key"])
    op.create_index("ix_user_schemas_user_email", "user_schemas", ["user_email"], unique=False)


def downgrade() -> None:
    """Restore the legacy schema when no email-based data exists."""
    inspector = sa.inspect(op.get_bind())
    columns = {column["name"] for column in inspector.get_columns("user_schemas")}
    if "user_id" not in columns:
        return

    op.drop_index("ix_user_schemas_user_email", table_name="user_schemas")
    op.drop_constraint("uq_user_schemas_email_key", "user_schemas", type_="unique")
    op.alter_column("user_schemas", "user_id", existing_type=sa.Integer(), nullable=False)
    op.drop_column("user_schemas", "user_email")
    op.create_unique_constraint("uq_user_schemas_user_key", "user_schemas", ["user_id", "key"])
    op.create_index("ix_user_schemas_user_id", "user_schemas", ["user_id"], unique=False)
