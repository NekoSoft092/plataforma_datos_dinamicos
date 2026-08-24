"""Create the user_schemas table in schemas_db.

Revision ID: 20260823_01
Revises:
Create Date: 2026-08-23
"""

from alembic import op
import sqlalchemy as sa


revision = "20260823_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create the dynamic user data table once."""
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("user_schemas"):
        return

    op.create_table(
        "user_schemas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_email", sa.String(length=320), nullable=False),
        sa.Column("key", sa.String(length=100), nullable=False),
        sa.Column("value", sa.String(length=1000), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_email", "key", name="uq_user_schemas_email_key"),
    )
    op.create_index("ix_user_schemas_user_email", "user_schemas", ["user_email"], unique=False)


def downgrade() -> None:
    """Remove the dynamic user data table."""
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("user_schemas"):
        op.drop_table("user_schemas")
