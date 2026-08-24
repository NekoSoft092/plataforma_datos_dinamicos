import os
import uvicorn
from contextlib import asynccontextmanager

from fastapi import FastAPI

from infrastructure.database import DatabaseConnections, DatabaseSettings
from infrastructure.database.migrations import run_schemas_migrations
from infrastructure.api.schema_definitions import router as schema_definitions_router
from infrastructure.api.schemas import router as schemas_router
from infrastructure.api.users import router as users_router
from infrastructure.persistence.schema import create_platform_tables
from infrastructure.persistence.user_seed import seed_platform_users


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create infrastructure adapters once and release their pools at shutdown."""
    database_settings = DatabaseSettings.from_environment()
    app.state.databases = DatabaseConnections.from_settings(database_settings)
    try:
        create_platform_tables(app.state.databases.platform.engine)
        run_schemas_migrations(database_settings.schemas_url)
        with app.state.databases.platform.session_context() as session:
            seed_platform_users(session)
        yield
    finally:
        app.state.databases.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(users_router)
app.include_router(schemas_router)
app.include_router(schema_definitions_router)


port_env: str | None = os.getenv('PORT', 8000)
port: int = int(port_env)
if __name__ == '__main__':
    uvicorn.run("main:app", port=port, reload=True)
