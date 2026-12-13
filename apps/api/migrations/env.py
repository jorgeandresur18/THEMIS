from alembic import context
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from themis.core.config import Settings

settings = Settings.load("themis_migrator")

if context.is_offline_mode():
    context.configure(url=settings.database_url, version_table_schema="atlas", literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = create_engine(settings.database_url, poolclass=NullPool, hide_parameters=True)
    with engine.connect() as connection:
        context.configure(connection=connection, version_table_schema="atlas")
        with context.begin_transaction():
            context.run_migrations()
