import os

from alembic import context
from sqlalchemy import Connection, create_engine, text
from sqlalchemy.pool import NullPool

from themis.core.config import Settings

settings = Settings.load("themis_migrator")
GUARDED = {"upgrade", "downgrade", "stamp"}


def authorize(connection: Connection) -> None:
    """Refuse unauthorized schema changes on a populated database (docs/ATLAS-ENVIRONMENTS.md).

    Installing into an empty database is allowed; any upgrade, downgrade or stamp of existing
    state requires THEMIS_AUTHORIZED_MIGRATION=<command>:<revision> matching the exact CLI call.
    """
    options = context.config.cmd_opts
    command = getattr(getattr(options, "cmd", (None,))[0], "__name__", None)
    populated = connection.execute(
        text("""
        SELECT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
                       WHERE n.nspname='atlas' AND c.relkind='r')
    """)
    ).scalar_one()
    if command is None:
        if populated:
            raise SystemExit("Migración programática no autorizada sobre una base poblada.")
        return
    if command not in GUARDED or (command == "upgrade" and not populated):
        return
    requested = f"{command}:{getattr(options, 'revision', '')}"
    if os.environ.get("THEMIS_AUTHORIZED_MIGRATION") != requested:
        raise SystemExit(
            f"Migración no autorizada ({requested}). Usa el procedimiento de "
            "docs/ATLAS-ENVIRONMENTS.md con respaldo verificado."
        )


if context.is_offline_mode():
    context.configure(url=settings.database_url, version_table_schema="atlas", literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = create_engine(settings.database_url, poolclass=NullPool, hide_parameters=True)
    with engine.connect() as connection:
        authorize(connection)
        connection.commit()
        context.configure(connection=connection, version_table_schema="atlas")
        with context.begin_transaction():
            context.run_migrations()
