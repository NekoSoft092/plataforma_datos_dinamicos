"""Programmatic Alembic runner for the schemas database."""

from pathlib import Path
from uuid import UUID

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy.engine.url import URL

from domains.entities.field import Field


_PROJECT_ROOT = Path(__file__).resolve().parents[3]


def run_schemas_migrations(database_url: str | URL) -> None:
    """Upgrade schemas_db to the latest revision before the API becomes ready."""
    command.upgrade(_alembic_config(database_url), "head")


def create_schema_table_migration(database_url: str | URL, schema_id: UUID, name: str, fields: tuple[Field, ...]) -> None:
    """Generate and apply an Alembic revision that creates one dynamic table."""
    config = _alembic_config(database_url)
    scripts = ScriptDirectory.from_config(config)
    heads = scripts.get_heads()
    if len(heads) != 1:
        raise RuntimeError("Schemas migrations must have exactly one head revision")

    revision = f"schema_{schema_id.hex}"
    migration_path = _PROJECT_ROOT / "migrations" / "schemas" / "versions" / f"{revision}_create_{name}.py"
    if not migration_path.exists():
        migration_path.write_text(_migration_source(revision, heads[0], name, fields), encoding="utf-8")

    command.upgrade(config, "head")


def _alembic_config(database_url: str | URL) -> Config:
    config = Config(str(_PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(_PROJECT_ROOT / "migrations" / "schemas"))
    database_url_text = database_url.render_as_string(hide_password=False) if isinstance(database_url, URL) else database_url
    config.set_main_option("sqlalchemy.url", database_url_text)
    return config


def _migration_source(revision: str, down_revision: str, name: str, fields: tuple[Field, ...]) -> str:
    columns = ["        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),"]
    columns.extend(f"        sa.Column({field.key!r}, {_sqlalchemy_type(field.data_type)}, nullable=True)," for field in fields)
    columns.append("        sa.PrimaryKeyConstraint('id'),")
    column_text = "\n".join(columns)
    return f'''\"\"\"Create dynamic table {name}.\"\"\"

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = {revision!r}
down_revision = {down_revision!r}
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        {name!r},
{column_text}
    )


def downgrade() -> None:
    op.drop_table({name!r})
'''


def _sqlalchemy_type(data_type: str) -> str:
    types = {
        "string": "sa.String(length=255)",
        "text": "sa.Text()",
        "integer": "sa.Integer()",
        "decimal": "sa.Numeric(precision=18, scale=2)",
        "boolean": "sa.Boolean()",
        "date": "sa.Date()",
        "datetime": "sa.DateTime(timezone=True)",
        "uuid": "postgresql.UUID(as_uuid=True)",
    }
    return types[data_type]
